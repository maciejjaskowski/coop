# 0014. Plain JSON files as storage, not a database

Status: Superseded by [0021](0021-pydantic-schema-validation.md)

## Context

Every piece of durable state in the hub (`state.json`, `comments.jsonl`,
`listeners.json`, `actions.json`, `read_state.json`, group `events.jsonl`)
needs to be stored and retrieved reliably, under concurrent access from the
server's threads and from Claude Code's own file edits.

## Decision

Every one of these is a plain file on disk — JSON for anything read/written
as a whole document (`state.json`, `listeners.json`, `actions.json`,
`read_state.json`), JSON-lines for anything append-only
(`comments.jsonl`, `events.jsonl`). No SQLite, no embedded or external
database of any kind. Concurrent writers within `server.py` itself are
serialized by one process-wide `threading.Lock()` (`_write_lock`); Claude
Code's own writes to `state.json` happen as ordinary file edits outside the
server's process entirely, coordinated only by convention (single-writer
discipline — see [0001](0001-separate-state-json-from-doc-html.md)), not by any
cross-process lock.

## Consequences

- Every piece of a doc's state is directly inspectable and editable with
  ordinary tools (`cat`, a text editor, `git`) — no query language or DB
  client needed to see or fix anything, which also makes it trivial for
  Claude Code itself to read and write state (it's just file I/O, not an API
  client).
- No transactions, no atomic multi-file writes, no query/index — "get me
  every unread reply across every doc" or "search comments across all docs"
  would mean scanning every file by hand (`_tag_counts`,
  `_collect_reply_ids` in `server.py` already do this per-doc on every
  `/api/docs` call, i.e. no caching of derived state either).
- No enforced schema — a doc from an older template version, or with a
  slightly different shape (e.g. foreign/legacy "replies": ["a string",
  ...]), is never rejected at write time; instead code that checks
  `isinstance` silently and completely skips what it doesn't recognize
  (`server.py`'s `_collect_reply_ids` drops any reply that isn't a dict with
  an `id`, so it's never counted as read or unread), rather than surfacing
  an error.
- Storage grows without bound (no compaction of `comments.jsonl`/
  `events.jsonl`, no size limits) — acceptable at the number/size of docs one
  person maintains, not something that would survive at higher scale
  unattended.
