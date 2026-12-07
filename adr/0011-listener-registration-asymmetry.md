# 0011. Listener registration is add-only by Claude, clear-only by the browser

Status: Accepted

Note: [0049](0049-agent-heartbeat-and-per-comment-state.md) (Proposed) amends the
"no automatic timeout or liveness check" consequence below with heartbeats.
The add-only/clear-only split stays.

## Context

Multiple Claude Code agents might watch the same doc over its lifetime
(e.g. across separate conversations), and the hub's landing page wants to
show who's currently listening to each doc. Something needs to decide who is
allowed to add/remove an entry from that list.

## Decision

`<slug>/listeners.json` is server-owned and asymmetric by design:

- `POST /api/listen {doc, agent_id}` is the *only* per-doc listener endpoint
  Claude Code is ever told to call (`SKILL.md` step 5) — add-only and
  idempotent, it never removes an entry, and Claude Code is explicitly
  instructed never to call the corresponding clear endpoint itself.
- `POST /api/listeners/clear {doc, agent_id?}` is called only by the hub's
  own browser UI (the "x" next to a listener's name on `index.html`) — it
  removes one entry, or all of them if `agent_id` is omitted, and appends a
  `stop_listening` control line to `comments.jsonl` for each one actually
  removed so the affected agent finds out (`SKILL.md`'s `stop_listening`
  reaction).

The same add-only/clear-only split applies to `_groups/<group>/listeners.json`
via `/api/listen-group` (no group-level clear endpoint exists at all).

## Consequences

- A human always has the final say over which agents are "attached"
  to a doc — a Claude Code agent can volunteer itself but can never
  silently drop off the list or remove another agent's entry, so the
  landing page's listener display is trustworthy.
- A crashed or abandoned Claude Code agent leaves a stale entry in
  `listeners.json` forever until a human clears it from the UI — there's no
  automatic timeout or liveness check.
- Removing a listener is the *only* way a comment thread currently
  communicates "stop watching this" to a specific agent — it's overloaded
  as the sole cancellation mechanism (see `stop_listening` handling in
  `SKILL.md` step 6).
