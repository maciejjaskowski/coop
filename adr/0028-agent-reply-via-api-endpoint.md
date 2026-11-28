# 0028. The agent's own reply is posted through an API endpoint, not a direct file edit

Status: Accepted

Supersedes: [0004](0004-two-write-comment-reply-protocol.md) — write 2's
mechanism only (a direct `state.json` edit becomes an HTTP call); the
two-write shape itself (comment lands fast, reply/edit follows separately)
is unchanged.

Partially supersedes: [0033](0033-awaiting-user-input-field.md)'s claim that
`implementation_status`/`awaiting_user_input` have "no dedicated endpoint for
setting" — see "Extension" below. [0033](0033-awaiting-user-input-field.md)'s
clearing mechanism (`POST /api/awaiting/clear`) is unaffected.

Partially superseded by: [0035](0035-comment-landing-via-api-endpoint.md),
for this ADR's claim (in Context, below) that "landing someone else's
comment into the `comments` array... stays a direct file edit, unchanged."
The rest of this ADR (the agent's own reply text, and the
`implementation_status`/`awaiting_user_input` extension) is unaffected.

## Context

[0004](0004-two-write-comment-reply-protocol.md) describes reacting to a
comment as two writes to `state.json`: the comment lands first, then the
agent's reaction follows. Today, write 2 is a raw file edit performed by
the agent process itself — appending to the target's `replies` array,
bumping `version`, and writing the file directly, with no HTTP call, no
locking against the server's own writers, and no schema validation beyond
whatever the agent does by hand.

The owner decided this should change for the agent's own reply text
specifically: it should go through a new `POST /api/reply` endpoint instead
of a direct file edit, the same way a browser-authored comment already goes
through `POST /api/comment`. This does not extend to every agent-authored
write — landing someone else's comment into the `comments` array (`SKILL.md`
step 6.2) and editing a section's `html`/tags stay direct file edits,
unchanged. Only the agent's own reply text (`SKILL.md` step 6.3/6.4, write 2
of [0004](0004-two-write-comment-reply-protocol.md)'s protocol) moves.

The endpoint is deliberately narrow: it accepts `replies` only, not also an
`html` field. A single reaction that both edits `html` and posts a reply
(e.g. "change this to X" → rewrite `html`, then confirm "Done — updated
X.") becomes two separate operations — a direct file edit for `html`, and a
separate `POST /api/reply` call for the confirmation text — rather than one
call doing two things.

## Decision

A new route, `POST /api/reply`, lives in `routes_comments.py` alongside
`/api/comment` (the module that already owns comment/tag/listener
endpoints). It takes `{doc, section_id, text}`:

- 400 if `doc` or `section_id` is missing, same style as this module's other
  handlers.
- 404 `{"error": "unknown doc"}` if the doc's `state.json` doesn't load.
- 404 `{"error": "unknown section_id"}` if no section, item, or tab anywhere
  in the doc has that id.
- Otherwise, under `storage._write_lock`: append
  `{id: uuid4().hex, text, ts: now}` to that node's `replies` list, bump the
  doc's `version` by 1, write `state.json` back. Returns
  `{"ok": True, "id": <generated id>}`.

`SKILL.md` step 6.3/6.4 changes from "append to `replies` and write
`state.json` directly" to "call `POST /api/reply`" — the agent no longer
reads, mutates, or writes `state.json` for its own reply text.

### Extension: `implementation_status`/`awaiting_user_input` in the same call

[0033](0033-awaiting-user-input-field.md) added `implementation_status` and
`awaiting_user_input` as fields an agent sets on a target, but decided they'd
only ever be set via a direct `state.json` edit — the same shape `/api/reply`
itself replaced for reply text. `SKILL.md` step 5 had the agent do this as a
*separate* write right after `POST /api/reply`, which defeated part of the
point of this ADR: the agent was back to hand-rolling a `state.json`
read/mutate/write for these two fields, immediately next to a call that no
longer needs it for reply text.

`POST /api/reply` now optionally accepts two more keys in the same body:
`implementation_status` (free text) and `awaiting_user_input` (`null`, or
`{"active": bool, "note": str | null}`). When present, they're applied to the
*same* target the reply/call addresses, in the *same* `storage._write_lock`
section and the *same* `version` bump as the reply — never a second write.

Request shape: `{doc, section_id, text?, agent_id?, implementation_status?,
awaiting_user_input?}`.

- **Presence, not value, decides whether a field is touched.** The route
  checks whether the JSON key was present at all (FastAPI/pydantic's
  `model_fields_set`), not whether its value is non-null. A caller that omits
  `implementation_status` or `awaiting_user_input` entirely leaves that
  field's current value on the target untouched. This is what keeps every
  existing caller — which only ever sends `{doc, section_id, text,
  agent_id}` — unaffected: it never sets these keys, so these fields are
  never touched by its calls, same behavior as before this extension.
- **Clearing `awaiting_user_input` through this endpoint requires sending
  the key explicitly as `null`** — `{"awaiting_user_input": null}` — not
  omitting it. (Browser-side clearing still goes through the separate
  [0033](0033-awaiting-user-input-field.md) endpoint, `POST
  /api/awaiting/clear`; that endpoint and its "the one true not-waiting
  state is `null`" convention are unchanged.)
- **`text` may now be empty, as long as at least one of
  `implementation_status`/`awaiting_user_input` is present** — a status-only
  call that updates a target's status without appending a reply. 400
  `{"error": "reply needs text, implementation_status, or
  awaiting_user_input"}` if `text` is empty/absent and neither status key is
  present (the call must do at least one of the three things). When `text`
  is empty, no entry is appended to `replies` and the response's `id` is
  `null`.
- Setting these fields via a *direct* `state.json` edit (no `/api/reply`
  call at all) remains possible — this extension adds an endpoint path, it
  doesn't remove the direct-edit path [0033](0033-awaiting-user-input-field.md)
  described, which is still the only option for setting a status with no
  accompanying reply call in flight at all (e.g. a batch backfill script).
  In practice `SKILL.md` step 5 now points the agent at the combined
  `/api/reply` call whenever it's already replying to that target, since
  doing so costs nothing extra (same write, same version bump) and removes
  the hand-rolled read/mutate/write step entirely for that case.

## Consequences

- The agent's own reply now goes through the same validation, locking, and
  version-bump discipline every other write to `state.json` already has at
  the API layer, instead of relying on the agent to replicate that
  discipline by hand in a raw file edit.
- Landing a comment and editing `html`/tags are still direct file edits —
  this ADR narrows scope to reply text only, it doesn't move every
  agent-authored write behind an endpoint.
- A reaction that both edits `html` and confirms via reply now costs two
  operations instead of one combined file edit — accepted by the owner as
  the cost of keeping the new endpoint single-purpose.
- `state.json` can still be corrupted by a direct edit to `html`/tags/
  comments the same way as before — this ADR only closes that gap for
  reply text, `implementation_status`, and `awaiting_user_input`.
- An agent replying to a target and updating its status no longer needs two
  writes (one through `/api/reply`, one hand-rolled `state.json` edit) —
  one call, one write, one version bump covers both, closing the same gap
  for these two fields that this ADR already closed for reply text.
- A caller that wants to set `implementation_status`/`awaiting_user_input`
  with no reply and no `/api/reply` call at all (e.g. a batch script) still
  has the direct-edit path available — this extension adds an endpoint
  option, it doesn't remove the one [0033](0033-awaiting-user-input-field.md)
  described.
