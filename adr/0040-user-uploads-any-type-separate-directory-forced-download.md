# 0040. User uploads accept any file type, live in their own `uploads/` directory, and force a download unless their extension is a trusted image type

Status: Accepted

Supersedes: [0037](0037-image-attachments-upload-endpoint.md)'s image-only
content-type allow-list, its `<slug>/attachments/` storage location for
browser uploads, and its 415 response. The rest of
[0037](0037-image-attachments-upload-endpoint.md) -- the `multipart/form-data`
shape (`doc`+`file`), the server-generated uuid4 filename, the 400/404/413
error shapes, and "no new static mount, served by the existing catch-all" --
is unaffected.

## Context

`POST /api/attachment` only accepted a fixed list of image content-types
(PNG, JPEG, GIF, WebP, SVG). The owner wants any file type accepted through
this same paperclip/paste upload flow, including file types that can carry
executable content when opened by a browser (HTML, SVG with `<script>`, and
so on).

Separately, this package already has a second, unrelated place a file lands
on disk under a doc: `<slug>/attachments/`, written directly by Claude Code
via its own file-edit tool, the same convention it uses for `state.json` --
never through an HTTP route, and never subject to any upload restriction,
because the agent is a trusted author. That directory and this ADR's upload
endpoint happened to share a name by coincidence of `attachments.py`'s own
original naming, not by design: nothing ties them together, and the owner
wants the two trust domains kept apart on disk so a browser upload (an
untrusted human-supplied file) can never land in the same directory as, or
be confused with, an agent-authored file.

A file a user uploads is, by the owner's own description, something that
"must not be executable" ("jesli uzytkownik cos wrzuci, to to nie moze byc
wykonywalne") -- opening it in the browser must not run it. At the same
time, the owner wants a pasted/dropped image -- the feature's original use
case -- to keep rendering inline exactly as it always has: "ale jak wrzucam
obrazki, to chce zeby sie renderowaly tak, jak dotad" (when I upload images,
I want them to render inline as before). Browsers decide whether to execute
content (HTML, SVG with script, PDF with embedded JS, etc.) based on how a
response is served, not on the bytes' nominal "file type" alone: the
standard way to guarantee a response is never rendered/executed inline is
the `Content-Disposition: attachment` response header, which forces a
download instead. A response with no such header, and a type the browser is
willing to render, is exactly what lets a pasted screenshot's `<img>` tag
display it.

## Decision

**Storage**: user uploads move to `<DATA_DIR>/<slug>/uploads/<uuid4>[.ext]`,
a directory distinct from `<DATA_DIR>/<slug>/attachments/` (which remains
exclusively the agent's own direct-write directory, completely unaffected by
this ADR). The extension is taken from the upload's original,
browser-supplied filename (sanitized to a plain `.ext` shape, `[A-Za-z0-9]`,
1-10 characters -- anything else is dropped) rather than derived from a
content-type allow-list, since arbitrary content-types are now accepted and
many have no single canonical content-type to map from.

**`POST /api/attachment`** no longer checks the upload's declared
content-type at all -- any file type is accepted and saved. The 415
response for "only image uploads are supported" is removed; there is no
longer any way to trigger it. `MAX_ATTACHMENT_BYTES` (50MB) is unchanged and
still applies regardless of type -- it was already a disk-protection cap
unrelated to content-type, not a feature-scope restriction.

**Serving a user upload**: the existing catch-all `GET /{full_path:path}`
(`routes_docs.py`) gains one extra rule, checked only for a path whose second
component under `DATA_DIR` is `uploads` (i.e. `<slug>/uploads/...`, never
`<slug>/attachments/...` or anything else): if the file's extension is in a
small, fixed set of trusted image extensions (`attachments.IMAGE_EXTENSIONS`
-- `.png`, `.jpg`/`.jpeg`, `.gif`, `.webp`, `.svg`, the same five kinds
[0037](0037-image-attachments-upload-endpoint.md) used to exclusively
accept), the response is served exactly as before, with no extra header --
this is the carve-out that keeps a pasted screenshot rendering inline.
Every other extension gets `Content-Disposition: attachment` added to the
response unconditionally, forcing a download instead of inline
rendering/execution, regardless of what content-type `FileResponse` would
otherwise have guessed. The decision is made by the stored file's extension
because that's the only signal available at serve time -- no content-type or
trust metadata is persisted anywhere for an uploaded file.

`<slug>/attachments/` (agent-authored) is entirely untouched by this rule:
every file there keeps rendering inline exactly as it always has, with no
`Content-Disposition` header, regardless of extension -- the agent remains a
trusted author and this ADR does not change that.

## Consequences

- A user can now upload any file type (CSV, PDF, HTML, logs, archives,
  ...) through the same flow that previously only accepted images -- the
  feature the owner asked for.
- An uploaded HTML, SVG-with-script, or other potentially-executable file
  can never run in the browser merely by visiting its URL: it always
  downloads instead. A pasted/dropped image still renders inline exactly as
  before -- the only extensions exempted from the forced-download rule are
  the five pre-existing trusted image types.
- This inline/download split is extension-based, not content-sniffed: a
  user who deliberately renames a malicious file to end in `.png` before
  uploading it gets it served inline. This is accepted as out of scope --
  the owner's own single-user, localhost-only environment
  ([0008](0008-no-auth-localhost-only.md)) means the only person who could
  exploit this is the same person uploading the file.
- `<slug>/uploads/` and `<slug>/attachments/` are now two separate,
  never-overlapping per-doc directories with different trust levels and
  different serving rules -- a reader of this package's `app.py` module
  docstring (which lists every per-doc path under `DATA_DIR`) can no longer
  assume "attachments" means "anything a browser uploaded."
- An uploaded file is still never deleted by this ADR, same gap
  [0037](0037-image-attachments-upload-endpoint.md) already named and left
  open for user-uploaded files generally.
