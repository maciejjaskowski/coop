"""Group-specific file helpers and routes (ADR 0015, ADR 0025).

A "group" is a label a doc is created with (e.g. "cloudai") -- it does not
change how comments flow (still one comments.jsonl per doc). What it adds is
a way to watch a whole category of docs without knowing each one's slug
ahead of time; see module docstring in app.py for the on-disk layout.

May depend on models.py and storage.py only.
"""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from interactive_docs import storage
from interactive_docs.models import (
    ClearListenerRequest,
    CreateGroupRequest,
    GroupEvent,
    ListenGroupRequest,
    StopListeningLine,
)

router = APIRouter()


def _group_dir(group: str) -> Path:
    return (storage.DATA_DIR / "_groups" / storage._safe_name(group)).resolve()


def _group_events_file(group: str) -> Path:
    return _group_dir(group) / "events.jsonl"


def _group_listeners_file(group: str) -> Path:
    return _group_dir(group) / "listeners.json"


def _group_actions_file(group: str) -> Path:
    return _group_dir(group) / "actions.json"


def _append_group_event(group: str, event: dict[str, Any]) -> None:
    # Caller already holds storage._write_lock. One line per structural
    # change to a group's membership -- see app.py's module docstring for
    # the two event types (new_doc, archived) and why a group-watching
    # Claude Code session tails this alongside each member doc's own
    # comments.jsonl.
    group_dir = _group_dir(group)
    group_dir.mkdir(parents=True, exist_ok=True)
    event = {**event, "group": group}
    event.setdefault("id", uuid.uuid4().hex)
    event.setdefault("ts", datetime.now(timezone.utc).isoformat(timespec="seconds"))
    validated = GroupEvent.model_validate(event)
    with _group_events_file(group).open("a", encoding="utf-8") as f:
        f.write(validated.model_dump_json(exclude_none=True) + "\n")


@router.get("/api/groups")
def list_groups():
    # Every group a doc ever referenced already has a dir (created by
    # _append_group_event on doc creation/archive), and an explicitly
    # created-but-still-empty group (see POST /api/groups) is a dir with
    # no events.jsonl yet -- so a plain directory listing covers both.
    groups_dir = storage.DATA_DIR / "_groups"
    groups = sorted(p.name for p in groups_dir.iterdir() if p.is_dir()) if groups_dir.is_dir() else []
    return groups


@router.post("/api/groups")
def create_group(body: CreateGroupRequest):
    # Creates a group with no doc in it yet -- otherwise a group only comes
    # into existence implicitly, the first time a doc is created inside it
    # (see routes_docs.create_doc). Idempotent: an existing group dir is left
    # as-is.
    group = body.group
    if group is None or not group.strip():
        return JSONResponse(status_code=400, content={"error": "group must be a non-empty string"})
    group = storage._slugify(group)
    if not group:
        return JSONResponse(status_code=400, content={"error": "group produced an empty slug"})
    try:
        group_dir = _group_dir(group)
    except ValueError:
        return JSONResponse(status_code=400, content={"error": "bad group slug"})
    with storage._write_lock:
        group_dir.mkdir(parents=True, exist_ok=True)
    return {"group": group}


@router.post("/api/listen-group")
def listen_group(body: ListenGroupRequest):
    group = body.group
    agent_id = body.agent_id
    if not bool(group) or not bool(agent_id):
        return JSONResponse(status_code=400, content={"error": "listen-group needs group and agent_id"})
    try:
        listeners_file = _group_listeners_file(group)
    except ValueError:
        return JSONResponse(status_code=400, content={"error": "bad group slug"})
    with storage._write_lock:
        listeners_file.parent.mkdir(parents=True, exist_ok=True)
        listeners = []
        if listeners_file.exists():
            try:
                listeners = json.loads(listeners_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                listeners = []
        if not any(entry.get("agent_id") == agent_id for entry in listeners):
            listeners.append(
                {
                    "agent_id": agent_id,
                    "registered_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                }
            )
            listeners_file.write_text(json.dumps(listeners, indent=2), encoding="utf-8")
    return {"ok": True}


@router.post("/api/listeners/clear")
def clear_listener(body: ClearListenerRequest):
    doc = body.doc
    agent_id = body.agent_id
    if doc is None or not doc:
        return JSONResponse(status_code=400, content={"error": "listeners/clear needs doc"})
    try:
        listeners_file = storage._listeners_file(doc)
        comments_file = storage._comments_file(doc)
    except ValueError:
        return JSONResponse(status_code=400, content={"error": "bad doc slug"})
    with storage._write_lock:
        current = storage._read_listeners(doc)
        if bool(agent_id):
            listeners = [entry for entry in current if entry.get("agent_id") != agent_id]
        else:
            listeners = []
        removed_ids = [
            entry.get("agent_id") for entry in current if entry not in listeners and entry.get("agent_id")
        ]
        listeners_file.write_text(json.dumps(listeners, indent=2), encoding="utf-8")
        if removed_ids:
            shared_note = storage._shared_note_snapshot(doc)
            with comments_file.open("a", encoding="utf-8") as f:
                for removed_id in removed_ids:
                    control_line = StopListeningLine(
                        doc=doc,
                        agent_id=str(removed_id),
                        id=uuid.uuid4().hex,
                        ts=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                        template_version=storage._template_version(),
                        shared_note=shared_note,
                    )
                    f.write(control_line.model_dump_json(exclude_none=True) + "\n")
    return {"ok": True}
