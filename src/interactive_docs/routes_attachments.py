"""POST /api/attachment (ADR 0037): browser-initiated image upload for
comments/replies/sections/items/notes composed with a pasted or dropped
screenshot. This module is the only one that imports attachments.py, same
single-importer shape routes_notes.py already has for notes.py.

Depends on models.py and attachments.py only -- deliberately not storage.py's
DocState-reading surface, same reasoning as routes_notes.py: this handler
never needs anything from a doc's agent-facing state.json, only
attachments.py's own doc-existence/save helpers.
"""

from __future__ import annotations

from fastapi import APIRouter, File, Form, UploadFile
from fastapi.responses import JSONResponse

from interactive_docs import attachments

router = APIRouter()


@router.post("/api/attachment")
async def post_attachment(
    doc: str | None = Form(None), file: UploadFile | None = File(None)
):
    if not bool(doc):
        return JSONResponse(status_code=400, content={"error": "doc is required"})
    if file is None:
        return JSONResponse(status_code=400, content={"error": "file is required"})
    if not attachments.doc_exists(doc):
        return JSONResponse(status_code=404, content={"error": "unknown doc"})
    data = await file.read()
    try:
        url = attachments.save_attachment(doc, file.content_type or "", data)
    except attachments.UnsupportedContentType:
        return JSONResponse(
            status_code=415, content={"error": "only image uploads are supported"}
        )
    except attachments.AttachmentTooLarge:
        return JSONResponse(status_code=413, content={"error": "file too large (max 50MB)"})
    return {"ok": True, "url": url}
