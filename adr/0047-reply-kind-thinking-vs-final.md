# 0047. `POST /api/reply` gets an optional `kind` field so a bridge can post a model's thinking separately from its final answer

Status: Accepted

## Context

[0044](0044-pi-rpc-bridge-redispatch.md)'s pi-rpc bridge reads [Pi](https://pi.dev/)'s
own `--mode rpc` event stream and accumulates one piece of text per
comment — the model's final answer — from the stream's text-producing
events, posting that one piece back through the hub's existing
[0028](0028-agent-reply-via-api-endpoint.md) `POST /api/reply` endpoint.
Pi's event stream also carries a second, distinct kind of content for the
same turn: the model's own "thinking" (its intermediate reasoning,
separate from the answer it ultimately gives). The bridge's own event
handling previously had no branch for this content at all — every event
that wasn't the final-answer kind, this one included, was read and
discarded while waiting for the turn to finish.

This mirrors the experience of using the same underlying tool directly,
outside this project: a user typing into Pi's own prompt sees a visibly
separate "thinking" note before the final answer appears. A hub reader
watching the same comment thread through this bridge saw only the final
answer and nothing of the thinking that preceded it — not because the
content doesn't exist, but because the bridge threw it away before it
ever reached the hub.

## Decision

A reply posted through `POST /api/reply` may now carry an optional `kind`
field, stored on that reply's own entry in the target's `replies` array
alongside its existing `id`/`text`/`ts` fields. The field is a plain,
simple string, not presence-sensitive the way
[0033](0033-awaiting-user-input-field.md)'s `implementation_status`/
`awaiting_user_input` fields are on this same endpoint: there is no "clear
a reply's kind" operation to support, a reply's `kind` is fixed at the
moment it's created, so the field is either sent (giving that reply a
kind) or omitted (leaving it unset) — never set to a value and later
cleared.

Two values are meaningful today:

- Absent, or `null`: an ordinary reply — the only kind that existed before
  this decision, and still the default for every caller that never sends
  the field at all, byte-for-byte unchanged from the pre-0047 request
  body.
- `"thinking"`: a reply carrying a model's own intermediate
  reasoning/thinking content for a turn, rather than its final answer to
  the comment that triggered it.

The field is a plain passthrough string, not a closed enum validated
hub-side, the same openness [0028](0028-agent-reply-via-api-endpoint.md)'s
own `text` field already has — a future bridge or caller can introduce
its own additional kind without a hub-side schema change, the same way a
new agent identity needs no hub-side registration today.

### What a caller does with it

The pi-rpc bridge ([0044](0044-pi-rpc-bridge-redispatch.md)) is the first,
and so far only, caller that sets this field: its own event-reading loop
now accumulates thinking-producing events into a second, separate piece of
text alongside the final-answer text it already accumulated, and — only
when that thinking text turns out non-empty for a given turn — posts it as
its own `kind="thinking"` reply, strictly before posting the turn's
ordinary final-answer reply (`kind` omitted). A turn with no thinking
content posts exactly the one reply it always did; this decision never
turns a reply-less turn into one that gets a reply, and never turns a
single-reply turn into more than two.

### The hub UI's contract

Rendering is out of scope for this decision — a parallel concern owned by
whichever part of the project renders a doc's reply list — but the
contract a `kind="thinking"` reply is meant to satisfy is: rendered
collapsed by default, with the user able to expand it to read the full
thinking content, distinguishing it visually from an ordinary reply the
same list always showed in full. An absent/`null` `kind` must render
exactly as every reply rendered before this decision — collapsing nothing
new, hiding nothing new.

## Consequences

- A `pi-dev` doc watched by the pi-rpc bridge can now carry up to two
  replies per comment instead of always exactly one: a `kind="thinking"`
  reply when the model produced any thinking content for that turn,
  followed by its ordinary final-answer reply. A caller that only ever
  reads `replies` without inspecting `kind` sees one additional entry in
  that array for such a comment, in the same `{id, text, ts}` shape (plus
  the new field) it already knew how to parse.
- Every pre-0047 caller of `POST /api/reply` is unaffected: a request body
  that never includes `kind` behaves identically to before this decision,
  and the reply entries it produces carry `kind: null`, equivalent to the
  field not existing from that caller's point of view.
- The hub gains one new, simple, non-presence-sensitive field and no new
  endpoint, no new storage file, and no new writer of `state.json` —
  [0028](0028-agent-reply-via-api-endpoint.md)'s existing two-write
  protocol and single endpoint still own this write entirely.
- A reader that wants to skip or specially render thinking content can do
  so with one field check; a reader that does nothing differently simply
  sees an extra, ordinary-looking reply in the list.

## Amendment (Proposed): how the bridge keeps the thinking first

When Pi posts its own reply through `curl` during the turn, the end of the
turn comes after that reply. A thinking reply posted at the end of the turn
therefore landed after Pi's answer. The bridge now hands the thinking over
as soon as Pi has finished writing its reply call (`toolcall_end`), which is
before Pi runs the call, and posts it as the `kind="thinking"` reply then.
Thinking that Pi produces after its own reply is not posted, so a turn still
carries at most one thinking reply. A turn where Pi makes no reply call
keeps the old order: thinking, then the bridge's final-answer reply.
The same fallback holds when Pi emits no `toolcall_end` event for its reply
call: the thinking then comes back with the turn's result, and the bridge
posts it after Pi's own reply, as before this amendment. A failing hub call
while handing the thinking over is logged and does not end the turn.
