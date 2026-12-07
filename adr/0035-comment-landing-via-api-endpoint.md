# 0035. Landing a comment into `comments` is posted through an API endpoint, not a direct file edit

Status: Accepted

Partially supersedes: [0028](0028-agent-reply-via-api-endpoint.md)'s claim
that "landing someone else's comment into the `comments` array (`SKILL.md`
step 6.2)... stays a direct file edit, unchanged" -- see Context below. The
rest of [0028](0028-agent-reply-via-api-endpoint.md) (the agent's own reply
text, plus its `implementation_status`/`awaiting_user_input` extension) is
unaffected.

Narrows: [0004](0004-two-write-comment-reply-protocol.md)'s write 1 --
"append the comment itself to the target's `comments` array, bump `version`,
write `state.json`" moves from a direct file edit performed by the agent to
an HTTP call. The two-write shape itself (comment lands fast, reaction
follows separately) is unchanged.

## Context

[0028](0028-agent-reply-via-api-endpoint.md) moved the agent's own reply
text off a direct `state.json` edit and onto `POST /api/reply`, but
deliberately left landing someone else's comment (SKILL.md step 6.2, write 1
of [0004](0004-two-write-comment-reply-protocol.md)'s protocol) as a direct
file edit -- the agent would open `state.json`, find the target by
`section_id`, append the comment from the notification line to that target's
`comments` array, bump `version`, and write the file back, with no HTTP
call, no locking against the server's own writers beyond the agent's own
discipline, and no schema validation.

This is the same gap [0028](0028-agent-reply-via-api-endpoint.md) already
closed for reply text: a raw file edit the agent hand-rolls every time it
reacts to a comment, instead of a validated, locked, single-purpose
endpoint. Closing it here brings write 1 of the two-write protocol in line
with write 2.

The comment's own canonical record stays `comments.jsonl`, written once by
`POST /api/comment` (ADR 0017) when the browser first posts it -- this ADR
does not change that file or how it's written. Landing is a second, distinct
step: copying an already-posted comment's `{id, text, ts}` into the specific
target's `comments` array inside `state.json`, which is what makes it appear
in that section/item/tab's own thread. The server does not auto-merge
`comments.jsonl` into `state.json` at read time (e.g. inside `GET
/api/state`) -- landing remains an explicit, one-shot action the agent
triggers per comment, not a standing merge the server performs on its own.

## Decision

A new route, `POST /api/comment/land`, lives in `routes_comments.py`
alongside `/api/comment` and `/api/reply`. It takes `{doc, section_id,
comment_id}`:

- 400 `{"error": "comment/land needs doc, section_id and comment_id"}` if
  any of the three is missing.
- 404 `{"error": "unknown doc"}` if the doc's `state.json` doesn't load.
- 404 `{"error": "unknown section_id"}` if no section, item, or tab anywhere
  in the doc has that id.
- 404 `{"error": "unknown comment_id"}` if no line in `<doc>/comments.jsonl`
  has that `id`.
- Otherwise, under `storage.write_lock`: if the target's `comments` array
  already contains an entry with `id == comment_id`, return `{"ok": True,
  "id": comment_id}` without touching the file further -- **landing the same
  comment twice is a no-op**, not an error and not a duplicate entry. This
  is the only idempotency rule a caller needs to know: calling this endpoint
  more than once with the same `comment_id`/`section_id` pair is always
  safe.
- Otherwise, append `{id, text, ts}` (read verbatim from the matching
  `comments.jsonl` line, not regenerated) to that node's `comments` list,
  bump the doc's `version` by 1, write `state.json` back. Returns `{"ok":
  True, "id": comment_id}`.

`comments.jsonl` is read by this endpoint, never written -- its append-only
invariant ([0006](0006-comments-jsonl-append-only-one-way.md)) is
unaffected. `GET /api/state` and every other read path
are unaffected: no auto-merge of `comments.jsonl` into `state.json` is
introduced anywhere.

This endpoint deliberately does not call `storage.record_agent_write_metric`
(ADR 0031): that metric measures the agent's own response latency from the
*comment's own timestamp* to *now*, and landing is a precursor step taken
immediately on receiving the notification, before the agent has decided how
to react at all -- calling it here would record a near-zero latency for
every comment regardless of how long the actual reaction (write 2, via
`POST /api/reply` or a direct `html` edit) took, defeating the metric's
purpose.

`SKILL.md` step 6.2 changes from "append the comment to `comments`, bump
`version`, write `state.json` directly" to "call `POST /api/comment/land`"
-- the agent no longer reads, mutates, or writes `state.json` for this step.

## Consequences

- Write 1 of the two-write protocol now goes through the same validation,
  locking, and version-bump discipline every other write to `state.json`
  already has at the API layer, closing the same gap
  [0028](0028-agent-reply-via-api-endpoint.md) closed for write 2.
- The agent-authored fast path -- land the comment immediately, decide how
  to react afterward -- is unchanged in shape, only in mechanism (HTTP call
  instead of file edit).
- Idempotency is a property of the endpoint, not something the agent needs
  to reason about before calling it -- a notification handled twice (e.g.
  after a restart) lands its comment at most once.
- `comments.jsonl` keeps its single writer (`POST /api/comment`) and its
  append-only invariant; this ADR adds a reader, not a second writer.
- `state.json` can still be corrupted by a direct edit to `html`/tags the
  same way as before -- this ADR only closes the gap for comment-landing.
