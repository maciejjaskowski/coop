"""GET/POST /api/notes, PUT/DELETE /api/notes/{note_id} (ADR 0034): a doc's
own notes.json, exclusively server<->browser CRUD. This module is the only
one in the package that imports notes.py -- see that module's own docstring
and ADR 0034 for the full "no agent-facing route ever touches notes.json"
invariant and how tach.toml's module graph enforces it.

Depends on models.py and notes.py only -- deliberately not storage.py's
DocState-reading surface (no `_load_doc_state`, no `_find_target`): these
handlers never need anything from a doc's agent-facing state.json, only
notes.py's own doc-existence/read/write helpers.
"""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from interactive_docs import notes
from interactive_docs.models import PostNoteRequest, PutNoteRequest

router = APIRouter()


@router.get("/api/notes")
def get_notes(doc: str):
    try:
        exists = notes.doc_exists(doc)
    except ValueError:
        return JSONResponse(status_code=400, content={"error": "bad doc slug"})
    if not exists:
        return JSONResponse(status_code=404, content={"error": "unknown doc"})
    return [note.model_dump() for note in notes.read_notes(doc)]


@router.post("/api/notes")
def post_note(body: PostNoteRequest):
    doc = body.doc
    title = body.title
    if not bool(doc) or not bool(title):
        return JSONResponse(status_code=400, content={"error": "notes needs doc and title"})
    try:
        exists = notes.doc_exists(doc)
    except ValueError:
        return JSONResponse(status_code=400, content={"error": "bad doc slug"})
    if not exists:
        return JSONResponse(status_code=404, content={"error": "unknown doc"})
    note = notes.create_note(doc, title, body.body or "")
    return {"ok": True, "note": note.model_dump()}


@router.put("/api/notes/{note_id}")
def put_note(note_id: str, body: PutNoteRequest):
    doc = body.doc
    if not bool(doc):
        return JSONResponse(status_code=400, content={"error": "notes needs doc"})
    try:
        exists = notes.doc_exists(doc)
    except ValueError:
        return JSONResponse(status_code=400, content={"error": "bad doc slug"})
    if not exists:
        return JSONResponse(status_code=404, content={"error": "unknown doc"})
    updates = {
        key: value for key, value in body.model_dump().items()
        if key in body.model_fields_set and key != "doc"
    }
    updated = notes.update_note(doc, note_id, updates)
    if updated is None:
        return JSONResponse(status_code=404, content={"error": "unknown note_id"})
    return {"ok": True, "note": updated.model_dump()}


@router.delete("/api/notes/{note_id}")
def delete_note(note_id: str, doc: str):
    try:
        exists = notes.doc_exists(doc)
    except ValueError:
        return JSONResponse(status_code=400, content={"error": "bad doc slug"})
    if not exists:
        return JSONResponse(status_code=404, content={"error": "unknown doc"})
    if not notes.delete_note(doc, note_id):
        return JSONResponse(status_code=404, content={"error": "unknown note_id"})
    return {"ok": True}
