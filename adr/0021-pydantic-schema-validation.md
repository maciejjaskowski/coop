# 0021. Pydantic models validate JSON storage against a schema

Status: Accepted

Supersedes: [0014](0014-json-files-as-storage.md)

## Context

[0014](0014-json-files-as-storage.md) chose plain JSON/JSON-lines files for
every piece of durable state (`state.json`, `comments.jsonl`,
`listeners.json`, `actions.json`, `read_state.json`, group `events.jsonl`),
and explicitly accepted "no enforced schema" as a consequence: code tolerates
whatever shape a file happens to have, checking `isinstance` and skipping
what it doesn't recognize, rather than rejecting malformed or legacy data at
write time. The owner has decided that no-schema tradeoff no longer holds.
This decision is about validating the *content* of those files, not about
replacing them as a storage format — JSON and JSON-lines files on disk stay
exactly as described in 0014; nothing here introduces a database.

## Decision

Each on-disk file shape (`state.json`'s structure, a `comments.jsonl` line, a
`listeners.json` entry, an `actions.json` entry, `read_state.json`, a group
`events.jsonl` line) gets a corresponding Pydantic model. `server.py` (now
FastAPI-based, see [0020](0020-fastapi-server.md)) uses these models both at
the API boundary — request/response validation on every endpoint — and when
reading/writing the underlying files, so a file that doesn't match its
model's schema is rejected (or explicitly migrated) rather than silently
tolerated. The models live alongside `server.py` in the publishable
mechanism half of the repo, not in per-doc data.

## Consequences

- Malformed or legacy-shaped data (e.g. the "foreign/legacy `replies`: [a
  string, ...]" case called out in 0014) is now caught at read/write time
  instead of silently tolerated — a doc created against an older schema must
  be explicitly migrated (or a model must declare the old shape as a
  supported variant) rather than just happening to still parse.
- API request bodies get FastAPI's automatic validation (400s with a
  structured error on a bad request) for free, since the same Pydantic
  models back both the HTTP boundary and the on-disk shape.
- Every piece of a doc's state is still directly inspectable and editable
  with ordinary tools (`cat`, a text editor, `git`) — this ADR changes what
  *validates* the content, not the content's format (still JSON/JSON-lines)
  or the single-`threading.Lock()` concurrency model from 0014.
- Schema changes (adding a field, changing a shape) now require updating the
  corresponding Pydantic model everywhere it's used, and deciding how
  existing on-disk files that predate the change are handled — a cost 0014
  explicitly avoided by having no schema at all.
- This ADR records the decision; no model has been written and no existing
  file has been migrated or validated against one as of this writing (see
  `prd.md`, "Key Technical Decisions").
