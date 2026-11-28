# 0034. A doc's `notes.json` is structurally invisible to the agent

Status: Accepted by human, Implemented

## Context

The owner asked for per-doc user notes (free-form, markdown-bodied, each
independently titled and addressable — the "notatki" doc, 2026-11-26
grill-me) with one hard requirement: these notes must never be read or
written by Claude Code, or by the orchestrating session, ever. Unlike
`implementation_status`/`awaiting_user_input` ([0033](0033-awaiting-user-input-field.md))
or a reply ([0028](0028-agent-reply-via-api-endpoint.md)), which are
agent-authored signals the browser reads, a note is the reverse: a
browser-authored, browser-only artifact the agent has no business ever
seeing.

Every existing per-doc file (`state.json`, `comments.jsonl`,
`listeners.json`) is read by the shared `storage.py` module, which every
agent-facing route (`/api/reply`, `/api/comment`, `/api/section`, `/api/item`,
`GET /api/state`, `GET /api/instructions`, ...) already depends on. Adding a
notes field or file alongside those would put it one `storage.py` import away
from being readable by code that also serves the agent — a convention
("don't read this one") is the only thing that would stop that, and
conventions get missed under refactors.

## Decision

Notes live in their own file, `<DATA_DIR>/<slug>/notes.json`, a flat JSON
array of independently addressable notes: `{id, title, body, created_ts,
updated_ts}` (`NoteEntry` in `models.py`). `body` is raw markdown text — this
server never renders it; rendering is the browser's job.

**The invisibility guarantee is structural, not just a comment:**

- All notes.json read/write logic lives in one new leaf module, `notes.py`,
  which depends only on `models.py` and `storage.py` (for shared
  `DATA_DIR`/`_doc_dir`/`_write_lock` — one-directional: `storage.py` has no
  notes-related code and does not import `notes.py`).
- Exactly one module imports `notes.py`: the new `routes_notes.py`, which owns
  every notes endpoint and nothing else.
- `tach.toml` (ADR 0025) declares `routes_notes.py`'s dependency on
  `notes.py`, and does **not** add `interactive_docs.notes` to any
  agent-facing module's `depends_on` list (`routes_comments`, `routes_docs`,
  `routes_actions`, `groups`, `storage` itself). `pytest --tach` fails the
  build the moment any of those modules imports a `notes.py` function, even
  by accident during a future refactor — the guarantee doesn't depend on
  every future contributor remembering a rule.
- `routes_notes.py` itself never imports `storage.py`'s `DocState`-reading
  surface (`_load_doc_state`, `_find_target`, etc.) — it only needs
  `notes.py`'s own doc-existence/read/write helpers, so there's no path by
  which handling a notes request touches a doc's agent-facing state at all.
- `SKILL.md` is updated (by the hub maintainer, not this module) to tell the
  agent never to open, read, or write `<doc>/notes.json` directly, mirroring
  this structural guarantee as the instructional half of the same invariant
  for an agent that reads files directly instead of going through the API.

New endpoints, all in `routes_notes.py`:

- `GET /api/notes?doc=<slug>` — returns the doc's notes as a plain list
  (same convention as `GET /api/comments`). 404 `{"error": "unknown doc"}` if
  the doc doesn't exist.
- `POST /api/notes {doc, title, body?}` — creates a note. `id`/`created_ts`/
  `updated_ts` are always server-generated. 400 if `doc`/`title` missing, 404
  unknown doc. Returns `{"ok": True, "note": {...}}`.
- `PUT /api/notes/{note_id} {doc, title?, body?}` — edits a note.
  `title`/`body` are presence-sensitive, same convention as `/api/reply`'s
  `implementation_status`/`awaiting_user_input` ([0028](0028-agent-reply-via-api-endpoint.md)
  Extension): an omitted key leaves that field unchanged, a key sent at all
  (even as `""`) overwrites it. `updated_ts` is always refreshed. 404 unknown
  doc / unknown `note_id`. Returns `{"ok": True, "note": {...}}`.
- `DELETE /api/notes/{note_id}?doc=<slug>` — deletes a note. 404 unknown doc
  / unknown `note_id`. Returns `{"ok": True}`.

All four share `storage._write_lock`, the same process-wide write lock every
other doc-file write already uses (ADR 0005) — not a separate lock, so a
notes write and a state.json write can never race each other's file-level
I/O assumptions even though they touch different files.

Note: the generic static-file catch-all (`routes_docs.py`'s
`GET /{full_path:path}`) already serves any file under `DATA_DIR`, including
`notes.json`, exactly as it already does for `state.json`/`comments.jsonl`/
`listeners.json` — this ADR doesn't change or need to change that; it governs
what the *designed, documented* API surface and SKILL.md instruct the agent
to do, the same scope every other per-doc file's "ownership" already has
under ADR 0008's no-auth-localhost-only model.

## Consequences

- A user can create, edit, and delete their own private per-doc notes
  entirely from the browser, with zero agent involvement in the read or
  write path.
- The "agent never touches notes.json" guarantee is enforced by `tach`, not
  just by a comment or a convention — a future PR that tries to import
  `notes.py` from an agent-facing module fails CI instead of silently
  working.
- One more per-doc file (`notes.json`) and one more route module
  (`routes_notes.py`) to maintain, following the same CRUD-endpoint,
  server-owns-the-file shape `listeners.json`/`/api/awaiting/clear`
  ([0033](0033-awaiting-user-input-field.md)) already established.
- `SKILL.md` carries an explicit "never open notes.json" instruction as the
  instructional backstop for an agent that bypasses the API and reads files
  directly — the structural guarantee above only covers this package's own
  HTTP routes, not what an agent process could technically do on disk.
