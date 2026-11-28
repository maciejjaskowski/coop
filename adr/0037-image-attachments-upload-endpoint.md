# 0037. Image attachments are uploaded via a dedicated endpoint and stored as plain files, referenced by markdown image syntax

Status: Partially superseded by [0040](0040-user-uploads-any-type-separate-directory-forced-download.md)
-- the image-only content-type allow-list, the `<slug>/attachments/` storage
location for browser uploads, and the 415 response belong to
[0040](0040-user-uploads-any-type-separate-directory-forced-download.md), not
this ADR. The two-field `multipart/form-data` shape (`doc`+`file`), the
server-generated uuid4 filename (never the browser-supplied original name),
the 400/404/413 error shapes, and "no new static mount, served by the
existing catch-all" belong to both ADRs equally and are not in conflict.

## Context

A comment, reply, section, item, or private note's content is markdown text
(rendered client-side via marked.js in doc.html). The owner wants to paste or
drop a screenshot into any of these while composing, the same way a chat
client or issue tracker lets an image ride along with a text message, without
the hub growing a second content type alongside markdown text.

A pasted/dropped image has no home yet at compose time: a comment draft has
no id until it's actually posted, a note or section's markdown is just a
string field on `state.json`/`notes.json`. There is nowhere server-side to
attach the bytes to *at the moment of paste* — the upload has to produce
something the still-being-typed markdown text can reference immediately, the
same way any markdown image works: `![](<path-or-url>)`. The browser then
splices that into the textarea at the cursor, and the existing marked.js
render path displays it inline with no new client-side image-handling logic
beyond "turn the upload result into standard markdown."

Scope is deliberately narrowed to images (screenshots), not arbitrary files —
matching the feature as discussed with the user, not a general-purpose
attachment system. A generous but firm size ceiling is wanted purely as a
disk-protection safety net (an accidental multi-GB paste should not be able
to fill the disk), not as a product-facing restriction the user would ever
expect to hit.

## Decision

New module `attachments.py`, alongside `notes.py`'s precedent for a
self-contained on-disk feature with its own storage helpers, and
`routes_attachments.py` for the one HTTP route, alongside `routes_notes.py`'s
precedent for a thin, single-purpose route module. Depends on `storage.py`
only (`DATA_DIR`/`_doc_dir`/`_write_lock`), same shared-helper reuse as
`notes.py`.

**Storage**: `<DATA_DIR>/<slug>/attachments/<uuid4>.<ext>`, one file per
upload. The filename is always server-generated from `uuid.uuid4()` plus an
extension derived from the upload's declared content-type — never the
browser-supplied original filename, which is discarded entirely after
upload (untrusted input: it could collide with another upload, encode a path
traversal attempt, or carry no extension at all).

**`POST /api/attachment`**, browser-initiated, `multipart/form-data` with
fields `doc` (the slug) and `file` (the binary):

- 400 `{"error": "doc is required"}` / `{"error": "file is required"}` if
  either field is missing.
- 404 `{"error": "unknown doc"}` if the doc doesn't exist (checked via
  `attachments.doc_exists`, a directory check, same shallow existence check
  `notes.py` already uses — this module has no reason to parse
  `state.json`).
- 415 `{"error": "only image uploads are supported"}` if the upload's
  content-type isn't one of a fixed allow-list of image types (PNG, JPEG,
  GIF, WebP, SVG) — the scope boundary from Context, enforced server-side as
  the real gate (the frontend's file-input `accept` attribute and paste
  handler are a first line of defense, not the enforcement point: a crafted
  request can always skip past client-side checks).
- 413 `{"error": "file too large (max 50MB)"}` if the upload exceeds
  `attachments.MAX_ATTACHMENT_BYTES` (50MB) — the disk-protection safety net
  from Context, not a value the user is expected to ever approach with a
  real screenshot.
- Otherwise: write the file under
  `<DATA_DIR>/<slug>/attachments/<uuid4>.<ext>`, return `200 {"ok": true,
  "url": "<slug>/attachments/<uuid4>.<ext>"}`.

No `agent_id` field and no call to `storage._record_api_reply_metric` — this
isn't an agent-authored write, same family as `/api/shared-note` and
`/api/notes`.

**Serving the file back**: no new route or static mount is added.
`routes_docs.py`'s existing catch-all `GET /{full_path:path}` already serves
any file that resolves inside `DATA_DIR` (that's how `<slug>/doc.html` itself
is served) — a file saved at `<DATA_DIR>/<slug>/attachments/<uuid4>.<ext>` is
therefore already reachable at the relative path `<slug>/attachments/<uuid4>.<ext>`
with zero additional code. The `url` this endpoint returns is exactly that
relative path, which the browser splices into `![](<url>)` in the textarea
being composed; marked.js then renders it as an inline image using the
existing rendering path, the same as any other markdown image reference.

**No agent read-path changes.** The agent needs no new endpoint or tool
support: once an uploaded image's path appears in markdown text the agent
already reads (a comment's text, a section's `html`, a note's `body`), it
locates the file directly on disk via its existing Read tool, which already
supports image content — the same way it reads any other file a doc
references by relative path.

## Consequences

- A comment/reply/section/item/note can carry an inline screenshot with no
  new content type, no new field on `DocState`/`NoteEntry`, and no agent-side
  tooling change — the markdown text is still the single source of truth for
  a target's content, the image is just a URL embedded in it like any other
  markdown image.
- `<DATA_DIR>/<slug>/attachments/` is a new per-doc directory alongside
  `state.json`/`comments.jsonl`/`notes.json`, but needs no schema of its own
  — it is addressed purely by filename, with no index file listing what's
  there: nothing needs to enumerate it, only resolve a path mentioned in
  already-read markdown text.
- An uploaded file is never deleted by this ADR — removing an attachment
  (e.g. because the comment referencing it was edited) is a future gap, not
  solved here; an orphaned file under `attachments/` simply sits unused.
- The content-type allow-list and the 50MB cap are both enforced once,
  server-side, in `attachments.py` — the only place a maliciously-crafted
  request (bypassing any client-side check) can still be stopped.
- Reusing the existing catch-all static route means this feature adds no new
  attack surface for path traversal beyond what `routes_docs.py` already
  guards against (`target.is_relative_to(DATA_DIR)`) — the uuid4 filename
  this endpoint itself generates never contains `/` or `..` to begin with.
