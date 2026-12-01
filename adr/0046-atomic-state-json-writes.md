# 0046. `state.json` writes are atomic; a parse failure is a real error, not "doc not found"

Status: Accepted

## Context

[0005](0005-one-shared-server-process-on-one-port.md)'s `_write_lock` only
serializes writers inside `server.py`'s own process. It protects nothing
else: a reader never takes it (`_load_doc_state` is lock-free, called from
many request handlers and from `/api/docs`' listing loop), and
[0001](0001-separate-state-json-from-doc-html.md)'s other writer -- Claude
Code's own direct file edits to `state.json` -- happens entirely outside
`server.py`'s process and was never meant to take a Python-process-local
lock in the first place. [0028](0028-agent-reply-via-api-endpoint.md) and its
siblings (`/api/reply`, `/api/comment/land`, `/api/section`, `/api/item`,
`/api/shared-note`) additionally made `server.py` itself a second writer of
`state.json` alongside Claude Code, through the same lock -- so "the same
doc, two writers" is not a hypothetical, it is this project's own normal
operation whenever an agent and the browser interact with a doc around the
same time.

Writing `state.json` with a plain `Path.write_text()` means the file is
briefly truncated-then-rewritten in place. A lock-free reader (in this
process or another) that reads during that window sees a torn, half-written
file -- `json.loads` raises `JSONDecodeError`. Before this ADR,
`_load_doc_state` caught that exception and returned `None`, the same value
it returns for a doc that was never created -- collapsing "this write raced
a read" into "this doc does not exist".

## Decision

- `_write_doc_state` writes the full new content to a temp file in the same
  directory, `fsync`s it, then `os.replace()`s it onto `state.json`.
  `os.replace` is atomic on the same filesystem: every reader, with or
  without `_write_lock`, in this process or another, always sees either the
  complete prior content or the complete new content -- never a torn one.
- `_load_doc_state` no longer treats `json.JSONDecodeError` as "not found".
  `FileNotFoundError`/`OSError` (the file genuinely isn't there, or can't be
  read) and a schema-validation failure (the file parses but isn't a
  `DocState`) still return `None`, the same tolerant-of-missing/malformed
  contract every caller already relies on. A `JSONDecodeError` is now
  real: with torn reads eliminated by the atomic write above, it can only
  mean the file on disk is genuinely corrupt (hand-edited into invalid JSON,
  disk-level corruption, etc.), so it is raised instead of being hidden.
  The one caller that lists every doc at once (`routes_docs.list_docs`,
  `GET /api/docs`) still must not let one corrupt doc take the whole listing
  down, so it catches `JSONDecodeError` itself at the loop, preserving the
  "a malformed doc is skipped" behavior `/api/docs` already documented for
  itself -- every single-doc route (`GET /api/state`, `/api/reply`, etc.)
  instead lets it surface as an unhandled exception (a 500), which is a more
  honest answer than a 404 for a doc that does exist but is corrupt.

## Consequences

- No reader can ever observe a torn `state.json` again, regardless of which
  of the doc's writers (Claude Code's own edit, or any `server.py` route
  under `_write_lock`) is mid-write, and regardless of whether the reader
  itself holds `_write_lock`.
- A genuinely corrupt `state.json` is now visible (an exception, surfaced as
  a 500 by most routes) instead of silently indistinguishable from a doc
  that was never created, at the cost of `/api/docs`' listing loop needing
  its own explicit tolerance for that same case so one bad doc doesn't 500
  the whole hub's doc list.
- `_write_doc_state` now does one extra `mkstemp`/`fsync`/`os.replace` per
  write instead of one `write_text()` -- still "a plain file on disk"
  ([0014](0014-json-files-as-storage.md)), just written via the standard
  write-temp-then-rename idiom instead of in place.
