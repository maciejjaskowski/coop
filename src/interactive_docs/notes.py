"""notes.json (ADR 0034): a doc's own user notes, exclusively browser<->
server. No agent-facing code path in this package ever reads or writes this
file -- not /api/reply or any of its siblings, not GET /api/state, not GET
/api/instructions. routes_notes.py is the *only* module that imports this
one; no agent-facing route module (routes_comments.py, routes_docs.py,
routes_actions.py, groups.py) depends on `interactive_docs.notes` in
tach.toml, so none of them can import a function from here even by accident
-- `pytest --tach` fails the build the moment one tries. This is the
structural half of the "agent must never touch notes.json" guarantee;
SKILL.md carries the instructional half for an agent reading raw files
directly instead of going through the API.

Depends on storage.py for its shared DATA_DIR/_doc_dir/_write_lock (so test
isolation via `monkeypatch.setattr(storage, "DATA_DIR", tmp_path)` still
works here, and all doc-file writes across the whole package still serialize
through the one process-wide lock per ADR 0005) -- one-directional: storage.py
itself has no notes.json-related code and does not import this module.
"""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from pydantic import ValidationError

from interactive_docs import storage
from interactive_docs.models import NoteEntry


def _notes_file(slug: str) -> Path:
    return storage._doc_dir(slug) / "notes.json"


def doc_exists(slug: str) -> bool:
    # Deliberately a directory check, not storage._load_doc_state -- this
    # module has no business parsing state.json just to confirm a doc
    # exists; it stays entirely off that read path.
    return storage._doc_dir(slug).is_dir()


def read_notes(slug: str) -> list[NoteEntry]:
    f = _notes_file(slug)
    if not f.exists():
        return []
    try:
        raw = json.loads(f.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []
    notes: list[NoteEntry] = []
    for entry in raw if isinstance(raw, list) else []:
        try:
            notes.append(NoteEntry.model_validate(entry))
        except ValidationError:
            continue
    return notes


def _write_notes(slug: str, notes: list[NoteEntry]) -> None:
    payload = [n.model_dump() for n in notes]
    _notes_file(slug).write_text(json.dumps(payload, indent=2), encoding="utf-8")


def create_note(slug: str, title: str, body: str) -> NoteEntry:
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    note = NoteEntry(id=uuid.uuid4().hex, title=title, body=body, created_ts=now, updated_ts=now)
    with storage._write_lock:
        current = read_notes(slug)
        current.append(note)
        _write_notes(slug, current)
    return note


def update_note(slug: str, note_id: str, updates: dict[str, str]) -> NoteEntry | None:
    # `updates` carries only the keys the caller actually sent (see
    # routes_notes.py's use of PutNoteRequest.model_fields_set) -- a key
    # absent from `updates` leaves that field on the note untouched, same
    # presence-sensitive convention /api/reply's status fields use.
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with storage._write_lock:
        current = read_notes(slug)
        for i, note in enumerate(current):
            if note.id != note_id:
                continue
            data = note.model_dump()
            data.update(updates)
            data["updated_ts"] = now
            updated = NoteEntry.model_validate(data)
            current[i] = updated
            _write_notes(slug, current)
            return updated
    return None


def delete_note(slug: str, note_id: str) -> bool:
    with storage._write_lock:
        current = read_notes(slug)
        remaining = [note for note in current if note.id != note_id]
        if len(remaining) == len(current):
            return False
        _write_notes(slug, remaining)
        return True
