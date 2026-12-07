# 0049. Agents send heartbeats, and each comment carries its own agent state

Status: Accepted (accepted by the product owner, 2026-12-06)

Amends [0011](0011-listener-registration-asymmetry.md) (listener liveness) and
extends [0028](0028-agent-reply-via-api-endpoint.md) (reply path).

## Context

A listener entry never expires (ADR 0011). A crashed agent looks the same as a
live one, so the user may wait for an agent that is gone. The user also
cannot see whether the agent works on one given comment. The hub needs a
liveness signal and a per-comment progress signal, and both must come from agent
events, not from guesses.

## Decision

Liveness:

- `POST /api/heartbeat {doc, agent_id}` sets `last_seen` on that agent's entry in
  `listeners.json`. It returns 404 `unknown listener` if the agent is not
  registered. A heartbeat never adds a listener, so a listener cleared by the
  human stays cleared.
- `POST /api/listen` also sets `last_seen`. It stays add-only and idempotent.
- The server computes, on every read, for each listener: `silent` (now minus
  `last_seen` is more than the silence timeout; `last_seen` falls back to
  `registered_at`) and `silent_seconds`. The server never stores these.
- The server never removes a listener because of a timeout. Only the browser
  clears a listener. The add-only/clear-only split of ADR 0011 stays.
- A new heartbeat makes a silent listener live again with no human action.
- The silence timeout comes from the config object (default 120 seconds, env
  `INTERACTIVE_DOCS_AGENT_SILENCE_TIMEOUT`).
- Per doc, `agent_silent_seconds` is the smallest `silent_seconds` when the doc
  has at least one listener and all listeners are silent. Otherwise it is null.

Per-comment state:

- A comment in a section has an optional `agent_state`: `received`, `working`
  or `answered` (absent means only sent), with `agent_state_ts`.
- `POST /api/comment/land` sets `received`. A repeated landing never lowers a
  later state.
- `POST /api/reply` accepts optional `comment_id` and `comment_state`
  (`working` or `answered`). A `comment_id` with text and no `comment_state`
  means `answered`. A reply with only `comment_id` and `comment_state` is valid.
  An unknown `comment_id` returns 404. States only move forward.
- A reply without the new fields works as before.

## Consequences

- The "no automatic timeout or liveness check" consequence of ADR 0011 no longer
  holds. Liveness is reported, but the list of listeners is still owned by the
  human.
- Each agent skill and each bridge must send heartbeats (see `SKILL.md`, ADR
  0012 watcher loop, and ADR 0044 bridge). An agent that does not send them is
  shown as silent after the timeout.
- The bridge sends heartbeats only when `poll_once` runs, so a slow
  `refresh_watched_groups` can delay them. The 30 second interval has a margin of
  4 times to the 120 second timeout.
- The bridge sends `working` before the Pi call and `answered` with the final
  reply, so the agent state of each comment reaches working, then answered.
- Existing `listeners.json` files without `last_seen` stay valid.

## Open product-owner choices

- The default silence timeout (120 seconds) and the recommended heartbeat
  period (30 seconds).
- Alternative not taken: a silent agent also raises `awaiting_user_input`
  (ADR 0033). This is not done, because a silent agent is not a request for
  user input.
