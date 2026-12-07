---
ui_principle: No lost communication
adr: [adr/0057-owner-request-marker-for-owner-only-endpoints.md]
findings: []
severity: medium
priority: blocked
---

# Apply the owner-request marker to PUT /api/agent-instructions

## Problem
BLOCKED on the human accepting ADR 0057 (owner-request marker for owner-only endpoints); it is Proposed now. Do not start before it is Accepted. Then PUT /api/agent-instructions must require the marker like the other owner-only endpoints.

## Acceptance criteria
- [ ] PUT /api/agent-instructions rejects a request without the marker and accepts one with it.
- [ ] The UI editor sends the marker.

## Test plan
- A test per acceptance criterion; each fails without the fix.
