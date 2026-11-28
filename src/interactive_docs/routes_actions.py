"""Actions three-scope merge (ADR 0016) and the /api/actions routes.

An action is a predefined {id, label, text} macro -- clicking its button in
doc.html posts `text` as a normal comment, same as if typed by hand. May
depend on models.py, storage.py, and groups.py, but not on routes_docs.py or
routes_comments.py.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from interactive_docs import groups, storage
from interactive_docs.models import ActionEntry, PromoteActionRequest, SetActionRequest

router = APIRouter()

# Standard actions shipped with every doc, regardless of group/thread --
# the "template" scope in the three-level merge (template -> group -> doc).
# Served from here (not hardcoded a second time in doc.html) so this file
# stays the single source of truth for what "template defaults" means, the
# same way SKILL.md is proxied fresh from disk by /api/instructions instead
# of being copied into the page.
DEFAULT_ACTIONS = [
    {"id": "looks-good", "label": "Looks good", "text": "Looks good."},
    {"id": "needs-changes", "label": "Needs changes", "text": "Needs changes."},
    {"id": "done", "label": "Done", "text": "Done."},
]


def _read_actions_file(path: Path) -> list[dict[str, Any]]:
    # Shared by a doc's own actions.json and a group's -- missing file
    # (never created yet) is treated as an empty list, same tolerance
    # storage._read_listeners gives listeners.json. A malformed entry is
    # skipped rather than failing the whole merge.
    if not path.exists():
        return []
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []
    actions: list[dict[str, Any]] = []
    for entry in raw if isinstance(raw, list) else []:
        try:
            actions.append(ActionEntry.model_validate(entry).model_dump())
        except ValidationError:
            continue
    return actions


def _upsert_action(path: Path, action: dict[str, Any]) -> None:
    # Caller already holds storage._write_lock. Upsert by id into the
    # actions.json at `path`, creating the file (and its parent dir) if this
    # is the first action ever written at that scope.
    actions = _read_actions_file(path)
    actions = [a for a in actions if a.get("id") != action["id"]]
    actions.append(action)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(actions, indent=2), encoding="utf-8")


def _merged_actions(doc: str) -> list[dict[str, Any]]:
    # template defaults -> group's actions.json -> doc's own actions.json,
    # later entries winning on id collision; each surviving entry is
    # tagged with which scope it came from last, for the UI's benefit
    # (only a "doc"-scope entry is promotable).
    merged: dict[str, dict[str, Any]] = {}
    for action in DEFAULT_ACTIONS:
        merged[action["id"]] = {**action, "scope": "template"}
    state = storage._load_doc_state(doc)
    group = state.group if state else None
    if bool(group):
        for action in _read_actions_file(groups._group_actions_file(group)):
            if action.get("id"):
                merged[action["id"]] = {**action, "scope": "group"}
    for action in _read_actions_file(storage._actions_file(doc)):
        if action.get("id"):
            merged[action["id"]] = {**action, "scope": "doc"}
    return list(merged.values())


@router.get("/api/actions")
def get_actions(doc: str = ""):
    try:
        storage._doc_dir(doc)
    except ValueError:
        return JSONResponse(status_code=400, content={"error": "bad doc slug"})
    if not doc or not storage._state_file(doc).exists():
        return JSONResponse(status_code=404, content={"error": "unknown doc"})
    return _merged_actions(doc)


@router.post("/api/actions")
def set_action(body: SetActionRequest):
    # actions.json is server-owned config, exactly like listeners.json --
    # created/edited only through this endpoint, by the browser or by
    # Claude Code, never by hand-editing the file directly. This is a
    # distinct mechanism from /api/tags: an action is written here and
    # now, not queued as a request for a watching Claude Code session to
    # apply later.
    scope = body.scope
    action_id = body.id
    label = body.label
    text = body.text
    if scope not in ("group", "doc"):
        return JSONResponse(status_code=400, content={"error": "scope must be 'group' or 'doc'"})
    if not isinstance(action_id, str) or not action_id.strip():
        return JSONResponse(status_code=400, content={"error": "action needs a non-empty id"})
    if not isinstance(label, str) or not label.strip():
        return JSONResponse(status_code=400, content={"error": "action needs a non-empty label"})
    if not isinstance(text, str) or not text.strip():
        return JSONResponse(status_code=400, content={"error": "action needs a non-empty text"})
    action = {"id": action_id.strip(), "label": label.strip(), "text": text.strip()}
    if scope == "group":
        group = body.group
        if not isinstance(group, str) or not group.strip():
            return JSONResponse(status_code=400, content={"error": "scope 'group' needs a non-empty group"})
        try:
            actions_file = groups._group_actions_file(group)
        except ValueError:
            return JSONResponse(status_code=400, content={"error": "bad group slug"})
    else:
        doc = body.doc
        if not isinstance(doc, str) or not doc.strip():
            return JSONResponse(status_code=400, content={"error": "scope 'doc' needs a non-empty doc"})
        try:
            actions_file = storage._actions_file(doc)
        except ValueError:
            return JSONResponse(status_code=400, content={"error": "bad doc slug"})
    with storage._write_lock:
        _upsert_action(actions_file, action)
    return {"ok": True, "action": action}


@router.post("/api/actions/promote")
def promote_action(body: PromoteActionRequest):
    # Copies an action from a doc's own actions.json into its group's
    # actions.json -- additive, not a move: the doc keeps its own copy.
    # Looks up the action in the doc's own file only (not the merged
    # list), so promoting never re-copies something the doc only
    # inherited from the group or template in the first place.
    action_id = body.id
    doc = body.doc
    if not isinstance(action_id, str) or not action_id.strip():
        return JSONResponse(status_code=400, content={"error": "promote needs a non-empty id"})
    if not isinstance(doc, str) or not doc.strip():
        return JSONResponse(status_code=400, content={"error": "promote needs a non-empty doc"})
    state = storage._load_doc_state(doc)
    if state is None:
        return JSONResponse(status_code=404, content={"error": "unknown doc"})
    group = state.group
    if group is None or not group:
        return JSONResponse(status_code=400, content={"error": "doc has no group to promote into"})
    own_actions = _read_actions_file(storage._actions_file(doc))
    match = next((a for a in own_actions if a.get("id") == action_id), None)
    if match is None:
        return JSONResponse(
            status_code=404, content={"error": "action id not found in this doc's own actions.json"}
        )
    try:
        group_actions_file = groups._group_actions_file(group)
    except ValueError:
        return JSONResponse(status_code=400, content={"error": "bad group slug"})
    with storage._write_lock:
        _upsert_action(group_actions_file, dict(match))
    return {"ok": True, "group": group, "action": match}
