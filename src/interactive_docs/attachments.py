"""Image attachments (ADR 0037): screenshots pasted/dropped while composing
a comment, reply, section, item, or note, uploaded via POST /api/attachment
(routes_attachments.py) and referenced afterwards by ordinary markdown image
syntax in that target's own text. Exclusively browser-initiated -- no
agent-facing route in this package ever writes here; the agent only ever
reads an attachment's bytes directly off disk via its own Read tool, once a
path to one appears in markdown text it already reads.

Depends on storage.py for its shared DATA_DIR/_doc_dir/_write_lock, same
shared-helper reuse notes.py already follows -- one-directional: storage.py
itself has no attachment-related code and does not import this module.
"""

from __future__ import annotations

import uuid
from pathlib import Path

from interactive_docs import storage

# Screenshots only (ADR 0037's scope), not arbitrary files -- checked against
# the upload's declared content-type, the only signal available at save time.
# This is the feature's scope boundary, not a security sandbox: a client
# that lies about its content-type is still writing an arbitrary blob to a
# uuid4-named file with one of these extensions.
ALLOWED_CONTENT_TYPES = {
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "image/gif": ".gif",
    "image/webp": ".webp",
    "image/svg+xml": ".svg",
}

# Purely a disk-protection safety net (ADR 0037), not a product-facing
# restriction -- no real screenshot is expected to come anywhere close.
MAX_ATTACHMENT_BYTES = 50 * 1024 * 1024


class UnsupportedContentType(ValueError):
    pass


class AttachmentTooLarge(ValueError):
    pass


def doc_exists(slug: str) -> bool:
    # Deliberately a directory check, not storage._load_doc_state -- same
    # shallow-existence convention notes.py's own doc_exists already uses;
    # this module has no business parsing state.json just to confirm a doc
    # exists.
    return storage._doc_dir(slug).is_dir()


def _attachments_dir(slug: str) -> Path:
    return storage._doc_dir(slug) / "attachments"


def save_attachment(slug: str, content_type: str, data: bytes) -> str:
    # Returns the relative path "<slug>/attachments/<uuid4>.<ext>" --
    # routes_docs.py's existing catch-all GET /{full_path:path} already
    # serves any file under DATA_DIR, so this is also the URL the browser
    # splices into the markdown text it's composing, with no new route.
    ext = ALLOWED_CONTENT_TYPES.get(content_type)
    if ext is None:
        raise UnsupportedContentType(content_type)
    if len(data) > MAX_ATTACHMENT_BYTES:
        raise AttachmentTooLarge(len(data))
    filename = f"{uuid.uuid4().hex}{ext}"
    with storage._write_lock:
        attachments_dir = _attachments_dir(slug)
        attachments_dir.mkdir(parents=True, exist_ok=True)
        (attachments_dir / filename).write_bytes(data)
    return f"{slug}/attachments/{filename}"
