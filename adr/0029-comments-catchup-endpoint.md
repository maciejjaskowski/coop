# 0029. A stateless `GET /api/comments` catch-up read closes the `tail -F` restart gap

Status: Accepted

Supersedes: [0004](0004-two-write-comment-reply-protocol.md) and
[0028](0028-agent-reply-via-api-endpoint.md) — the "how the agent reads a
comment" half of both (neither actually specified this; both only ever
covered the write/reply side). The two-write shape itself (0004) and
`POST /api/reply` (0028) are unchanged.

## Context

[0012](0012-tail-f-monitor-for-comment-watching.md) has the agent watch a
doc's `comments.jsonl` with `tail -n 0 -F`, wrapped in a Monitor call that
expires after at most 30 minutes and must be manually re-armed
(`SKILL.md` step 5).

`tail -n 0 -F` skips every line already in the file at the moment the `tail`
process (re)starts, by design — `-n 0` means "don't print history, only
what's appended from now on". This is correct the *first* time an agent
starts watching a doc. It is a silent data-loss bug every time a watch is
re-armed: if a comment is appended to `comments.jsonl` during the window
between the old Monitor expiring and the new `tail -F` actually starting,
that comment was never in the old process's output (it expired before the
line arrived) and will never be in the new process's output either (`-n 0`
deliberately discards it). No error, no log line, nothing — the comment
simply never reaches the agent, and the only way to notice is a human
re-reading the thread and finding an unanswered comment.

The owner confirmed the gap and agreed on the shape of the fix below. A
server-side per-agent progress cursor was explicitly considered and
rejected: it would turn
`listeners.json` from a registry (ADR 0011: add-only by the agent,
clear-only by the browser) into something that also tracks delivery
progress per agent, which this server's "dumb relay" design (ADR 0006:
`comments.jsonl` is just an append-only stream, nothing reads it but the
agent) deliberately doesn't do anywhere else.

## Decision

A new route, `GET /api/comments?doc=<slug>&since_id=<comment_id>`, lives in
`routes_comments.py` (the module that already owns the `comments.jsonl`
write path via `/api/comment`). `since_id` is optional.

- 404 `{"error": "unknown doc"}` if the doc's `state.json` doesn't load —
  same check and same convention `/api/reply` already uses.
- No `since_id`: return every line of that doc's `comments.jsonl`, parsed,
  in file order, as a JSON array. An empty/missing file returns `[]`.
- `since_id` given and found: return every line positionally *after* the
  line whose `id` equals `since_id` — position in the file, not
  timestamp-based (two lines can share a `ts`).
- `since_id` given but not found anywhere in that doc's `comments.jsonl`:
  404 `{"error": "unknown since_id", "first_id": <id of the first line, or
  null if empty>, "last_id": <id of the last line, or null if empty>}`. This
  is deliberate, not a fallback to "return everything" — an unknown
  `since_id` usually means the caller remembered a stale or wrong id (e.g.
  from a different doc), and silently returning the whole file would mask
  that bug instead of surfacing it.
- Every line type already written to `comments.jsonl` — a comment, and the
  `tag_request`/`stop_listening` control line variants — passes through
  unfiltered, exactly as `tail -F` already streams them today. This
  endpoint doesn't special-case any of them; `SKILL.md` step 6's existing
  per-type reaction logic is what interprets them, same as it already does
  for a live `tail -F` line.
- Stateless: this reads only `comments.jsonl`. It never reads or filters
  against `state.json`, and the server tracks no new per-agent progress
  anywhere (`listeners.json` stays a registry, not a cursor, per the
  Context section above). It answers exactly the question a live `tail -F`
  already answers — "what's in this file after this position" — just
  without requiring the watching process to have stayed alive continuously.

`SKILL.md` step 5 changes so that *every* time an agent (re-)arms a watch on
a thread — the first time it starts watching a doc, and every re-arm after
a Monitor expiry or any other interruption, with no distinction between the
two cases — it first calls `GET /api/comments?doc=<slug>&since_id=<id of
the last comment already landed into that doc's state.json, or omitted if
none yet>`, lands whatever comes back via the existing step-6 reaction
logic, and only then starts `tail -n 0 -F` for new comments going forward.
This single unified rule is what closes the gap: it's a real catch-up on a
re-arm, and a no-op (empty array back) in the common case where nothing was
missed, so it doesn't change today's behavior when there's genuinely
nothing to catch up on.

## Consequences

- The silent-loss window between a Monitor expiring and being re-armed is
  closed — every re-arm now re-synchronizes against `comments.jsonl` first,
  regardless of how long the gap was.
- An agent that loses track of its own last-landed comment id (e.g. a fresh
  session with no memory of it) can omit `since_id` entirely and safely
  re-process the whole file — step 6's existing per-type reaction logic
  already tolerates reprocessing a `stop_listening`/`tag_request` line it
  acted on before (each one fully replaces state, not accumulates), though
  reprocessing an already-landed plain comment would currently double-land
  it; the SKILL.md update keeps `since_id` as the normal path for exactly
  this reason.
- This endpoint does not help a case where the agent's own record of its
  last-landed id is *wrong* in a way that happens to still exist in the
  file (e.g. pointed at a different doc's id that happens to collide) — the
  404/`unknown since_id` path is just a best-effort way to surface that, if
  the id doesn't appear at all. A collision that does appear is
  undetectable from this endpoint alone.
- No new server-side state is introduced; `listeners.json` keeps its
  existing registry-only meaning (ADR 0011).
