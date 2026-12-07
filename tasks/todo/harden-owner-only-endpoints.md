---
ui_principle: No surprises
adr: [adr/0053-resolve-section-action.md]
findings: []
severity: low
priority: blocked
---

# Make the owner-only check of PUT /api/section/resolved stronger than "no agent_id"

## Problem
ADR 0053 says an agent request is refused. The code refuses a body that carries `agent_id`. An agent that omits `agent_id` can still Resolve a section. The same weakness holds for `POST /api/tasks/{id}/complete`, `POST /api/awaiting/clear` and `POST /api/hand-over`. `POST /api/hand-over/answer` is not owner-only: the agent calls it. The hub has no auth (ADR 0008).

## Acceptance criteria
- [ ] One owner-request check is used by every owner-only endpoint (Resolve, task complete, awaiting clear, hand-over request; not hand-over answer).
- [ ] The browser sends a marker that an agent following SKILL.md does not send. The marker name and value come from `config.yaml`.
- [ ] A test shows that a request without the marker is refused, for each owner-only endpoint.
- [ ] A new ADR (Proposed) records the choice, because it needs a human decision.

## Status
ADR draft exists: `adr/0057-owner-request-marker-for-owner-only-endpoints.md` (Proposed). Implementation waits on the owner accepting it.
