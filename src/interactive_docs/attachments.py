"""User uploads (ADR 0037, ADR 0040): any file a human pastes/drops while
composing a comment, reply, section, item, or note, uploaded via
POST /api/attachment (routes_attachments.py) and referenced afterwards by
ordinary markdown syntax in that target's own text. Exclusively
browser-initiated -- no agent-facing route in this package ever writes here;
the agent only ever reads an uploaded file's bytes directly off disk via its
own Read tool, once a path to one appears in markdown text it already reads.

Deliberately separate from `<slug>/attachments/`, which the agent itself
writes to directly (its own file-edit convention, not through this module or
any HTTP route) and which is served inline, unrestricted, because the agent
is a trusted author. This module's directory, `<slug>/uploads/`, holds
browser-uploaded files instead -- any type, not just images (ADR 0040). Of
those, the original image types (`IMAGE_EXTENSIONS`, the same five kinds this
endpoint used to exclusively accept) keep rendering inline exactly as before
-- the user wants pasted screenshots to look the same as always. Every other
newly-widened type (csv, pdf, html, log, zip, ...) is always served as a
forced download (routes_docs.py's catch-all sets Content-Disposition:
attachment for any non-image path under a doc's uploads/), so a file whose
type wasn't already trusted for inline rendering can never execute in the
browser.
"""

from __future__ import annotations

import re
import uuid
from pathlib import Path

from interactive_docs import storage

# Purely a disk-protection safety net (ADR 0037), not a product-facing
# restriction -- no real upload is expected to come anywhere close. Applies
# regardless of file type (ADR 0040 widened accepted types but did not touch
# this cap).
MAX_ATTACHMENT_BYTES = 50 * 1024 * 1024

# The pre-0040 image-only allow-list, kept as the set of extensions that keep
# rendering inline (no forced download) under <slug>/uploads/ -- ADR 0040's
# carve-out for the original screenshot-paste use case. Checked by the
# stored file's extension (routes_docs.py has no other signal available at
# serve time, only the file already on disk).
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}

# An uploaded file's extension is taken from its browser-supplied original
# filename (never trusted for anything else -- the filename itself is
# discarded, only this suffix survives) both so the stored file keeps a
# recognizable type for the forced-download prompt, and so routes_docs.py can
# tell an image upload (served inline) from any other upload (forced
# download) at serve time via IMAGE_EXTENSIONS above. Anything that doesn't
# look like a plain ".ext" suffix is dropped rather than risk smuggling a
# path separator or an oversized/garbage suffix into the stored filename.
_SAFE_EXTENSION_RE = re.compile(r"^\.[A-Za-z0-9]{1,10}$")


class AttachmentTooLarge(ValueError):
    pass


def doc_exists(slug: str) -> bool:
    # Deliberately a directory check, not storage._load_doc_state -- same
    # shallow-existence convention notes.py's own doc_exists already uses;
    # this module has no business parsing state.json just to confirm a doc
    # exists.
    return storage._doc_dir(slug).is_dir()


def _uploads_dir(slug: str) -> Path:
    return storage._doc_dir(slug) / "uploads"


def _safe_extension(original_filename: str) -> str:
    suffix = Path(original_filename or "").suffix
    return suffix if _SAFE_EXTENSION_RE.match(suffix) else ""


def save_attachment(slug: str, original_filename: str, data: bytes) -> str:
    # Returns the relative path "<slug>/uploads/<uuid4>[.ext]" --
    # routes_docs.py's existing catch-all GET /{full_path:path} already
    # serves any file under DATA_DIR, so this is also the URL the browser
    # splices into the markdown text it's composing, with no new route.
    if len(data) > MAX_ATTACHMENT_BYTES:
        raise AttachmentTooLarge(len(data))
    filename = f"{uuid.uuid4().hex}{_safe_extension(original_filename)}"
    with storage._write_lock:
        uploads_dir = _uploads_dir(slug)
        uploads_dir.mkdir(parents=True, exist_ok=True)
        (uploads_dir / filename).write_bytes(data)
    return f"{slug}/uploads/{filename}"
