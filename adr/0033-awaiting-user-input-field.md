# 0033. `awaiting_user_input` is a separate, browser-clearable field from `implementation_status`

Status: Partially superseded by [0028](0028-agent-reply-via-api-endpoint.md) —
the *setting* side only, when set through `POST /api/reply`: that ADR's
Extension drops this ADR's original "no endpoint for setting" claim for that
one path. The field itself, its agent-set/browser-cleared split, the direct-
edit setting path, and `POST /api/awaiting/clear` all carry forward
unchanged.

## Context

A `DocTarget` (section/item/tab) already carries `implementation_status`
(free text, agent-only, see storage.py's `_work_status_counts`): what the
agent is doing. There was no way for an agent to separately signal "I need
your input/decision here" — the user had asked for exactly this (grill-me
in the "work-status" doc, 2026-11-25), and explicitly said the two things
can be true at once: an agent can be mid-implementation (or mid-research)
*and* waiting on a user decision at the same moment.

A single enum field cannot hold both at once (one value at a time), so a
second, independent field is needed. The existing precedent for a
user-visible "status" field (`implementation_status`) is agent-only, with
no browser control to clear it — but the grill-me's final answer (Q4) was
that this new field should be bidirectional: the user wants a clear-from-
browser control, not just visibility, "podobnie jak dziś działają tagi"
(similar to how tags work today) in spirit (a user-facing control), though
mechanically closer to `/api/reply`'s direct write than to `/api/tags`'
queued `tag_request` (see Decision — clearing a bool needs no agent
judgment, so there's no reason to detour through the comment queue and wait
for an agent to apply it).

## Decision

New field on `DocTarget` (any section/item/tab, same `_walk_targets` reach
as `implementation_status`): `awaiting_user_input: {active: bool, note: str
| null} | None`, modeled as `AwaitingUserInput` in `models.py`.

- **Set by an agent**: either a direct `state.json` edit (same mechanism as
  `implementation_status`, no dedicated endpoint for that path) or, when the
  agent is already replying to the same target, via the same
  `POST /api/reply` call as the reply itself
  ([0028](0028-agent-reply-via-api-endpoint.md)'s Extension, which partially
  supersedes this ADR's original decision that there was no endpoint for
  setting either field) — one write, one version bump, instead of the
  reply's `/api/reply` call plus a separate direct edit for the status
  fields.
- **Cleared by the browser**: `POST /api/awaiting/clear {doc, section_id}`
  (`routes_comments.py`, same module as `/api/reply`/`/api/section`/
  `/api/item`). Looks up `section_id` via the existing recursive
  `storage._find_target` (works on any section/item/tab, not just
  top-level sections), sets `target.awaiting_user_input = None` (not
  `{"active": false, ...}` — `None` is the single "not waiting" state, same
  as the field's own default, so there's exactly one way to represent "not
  waiting" instead of two), bumps `state.version`, and writes `state.json`
  back under `storage._write_lock` — the same direct-write shape
  `/api/reply` ([0028](0028-agent-reply-via-api-endpoint.md)) already uses,
  not `/api/tags`' queued `tag_request` control line: clearing a bool is
  purely mechanical, it needs no agent interpretation, so queuing it for an
  agent to apply later would only add latency for no benefit.
- 400 if `doc`/`section_id` missing; 404 `{"error": "unknown doc"}` /
  `{"error": "unknown section_id"}`, same convention as `/api/reply`.
- No `storage._record_api_reply_metric` call — that call exists to record
  an *agent's* reply ([0031](0031-api-endpoints-record-metrics-synchronously.md)),
  and this endpoint has no `agent_id`; it's a browser action, not a reply.
- ToC rendering (ADR TBD, frontend-owned): visually merges with the
  existing unread "new" dot (one shared style/location), but remains a
  mechanically independent signal — unread clears automatically on view
  (ADR [0018](0018-read-tracking-via-implicit-mark-on-view.md)),
  `awaiting_user_input` persists until explicitly cleared (by an agent or
  by this endpoint).

This is additive: `implementation_status` is unchanged (still agent-only,
free text, no clear endpoint of its own).

## Consequences

- An agent can express "mid-work" and "waiting on you" simultaneously,
  which the user explicitly asked for and a single enum structurally could
  not provide.
- The user gets a reliable, binary "is anything waiting on me" signal on
  any target — reliable specifically because it's a bool the agent sets
  deliberately, not inferred from free text that might or might not be
  present.
- Unlike `implementation_status`, this field needs a dedicated clear
  endpoint, this ADR's new API surface area and test coverage, since the
  user asked for self-service clearing rather than waiting for the agent to
  turn it off.
- `state.json` can still be corrupted by a direct edit the same way as
  before — this ADR only adds one new field and one new narrow endpoint,
  same scope discipline [0028](0028-agent-reply-via-api-endpoint.md) and
  [0030](0030-agent-initiated-section-item-creation.md) already took.
