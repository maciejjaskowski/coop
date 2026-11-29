"""tasks.json (ADR 0039): a doc's own per-doc task list. Unlike notes.json
(ADR 0034), this file is NOT agent-invisible -- it's the opposite tradeoff:
the agent is the primary writer (creating a task, moving it through
new -> in-progress -> review), and the browser/user is the only one who may
ever move a task to "done". Both sides write exclusively through
routes_tasks.py's endpoints, never by direct file edit, per ADR 0028/0031/
0035's precedent of moving agent-facing writes off direct state.json/file
edits and onto API endpoints.

Depends on storage.py for its shared DATA_DIR/_doc_dir/_write_lock/
_comments_file/_template_version, same as notes.py and groups.py.
"""

from __future__ import annotations

import json
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path

from pydantic import ValidationError

from interactive_docs import storage
from interactive_docs.models import TASK_AGENT_STATUSES, TaskDoneLine, TaskEntry

MAX_NAME_WORDS = 6


def _tasks_file(slug: str) -> Path:
    return storage._doc_dir(slug) / "tasks.json"


def doc_exists(slug: str) -> bool:
    # Same directory-existence check notes.py's doc_exists uses -- no need to
    # parse state.json just to confirm a doc exists.
    return storage._doc_dir(slug).is_dir()


def validate_name(name: str) -> str | None:
    # Returns an error message, or None if `name` is valid -- max 6 words,
    # rejected outright (never silently truncated) per the finalized design.
    words = re.findall(r"\S+", name)
    if not words:
        return "task name must not be empty"
    if len(words) > MAX_NAME_WORDS:
        return f"task name must be at most {MAX_NAME_WORDS} words, got {len(words)}"
    return None


def read_tasks(slug: str) -> list[TaskEntry]:
    f = _tasks_file(slug)
    if not f.exists():
        return []
    try:
        raw = json.loads(f.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []
    tasks: list[TaskEntry] = []
    for entry in raw if isinstance(raw, list) else []:
        try:
            tasks.append(TaskEntry.model_validate(entry))
        except ValidationError:
            continue
    return tasks


def _write_tasks(slug: str, tasks: list[TaskEntry]) -> None:
    payload = [t.model_dump() for t in tasks]
    _tasks_file(slug).write_text(json.dumps(payload, indent=2), encoding="utf-8")


def create_task(slug: str, name: str) -> TaskEntry:
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    task = TaskEntry(
        id=uuid.uuid4().hex,
        name=name,
        status="new",
        source_doc=slug,
        created_ts=now,
        updated_ts=now,
    )
    with storage._write_lock:
        current = read_tasks(slug)
        current.append(task)
        _write_tasks(slug, current)
    return task


def set_status(slug: str, task_id: str, status: str) -> TaskEntry | None:
    # Caller (routes_tasks.py) is responsible for restricting `status` to
    # TASK_AGENT_STATUSES before calling this -- enforced there, not here, so
    # the one "done" exception (complete_task below) can share this same
    # read-modify-write shape without a status allowlist param.
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with storage._write_lock:
        current = read_tasks(slug)
        for i, task in enumerate(current):
            if task.id != task_id:
                continue
            updated = task.model_copy(update={"status": status, "updated_ts": now})
            current[i] = updated
            _write_tasks(slug, current)
            return updated
    return None


def complete_task(slug: str, task_id: str) -> TaskEntry | None:
    # The only path that may ever set status="done" (ADR 0039). On success,
    # also appends a "task_done" control line to the doc's comments.jsonl,
    # same tagging convention (including template_version, ADR 0038) as
    # groups.py's clear_listener appending its "stop_listening" line -- this
    # is how an already-running agent session discovers the completion
    # through its existing tail -F watch, with no extra polling.
    updated = set_status(slug, task_id, "done")
    if updated is None:
        return None
    comments_file = storage._comments_file(slug)
    with storage._write_lock, comments_file.open("a", encoding="utf-8") as f:
        control_line = TaskDoneLine(
            doc=slug,
            task_id=task_id,
            id=uuid.uuid4().hex,
            ts=datetime.now(timezone.utc).isoformat(timespec="seconds"),
            template_version=storage._template_version(),
            shared_note=storage._shared_note_snapshot(slug),
        )
        f.write(control_line.model_dump_json(exclude_none=True) + "\n")
    return updated


__all__ = [
    "MAX_NAME_WORDS",
    "TASK_AGENT_STATUSES",
    "complete_task",
    "create_task",
    "doc_exists",
    "read_tasks",
    "set_status",
    "validate_name",
]
