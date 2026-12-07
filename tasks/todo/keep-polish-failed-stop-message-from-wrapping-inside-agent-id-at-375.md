---
ui_principle: No lost communication
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
priority: P3
---

# Polish failed-stop message wraps inside the agent id at 375 px

## Problem
At 375 px the Polish `listeners.stop_failed` message breaks in the middle of the agent id.

## Evidence
- Follow-up from UI review 1 and 2 of listener-stop-ux (finding 3).

## Acceptance criteria
- [ ] The agent id does not break across lines at 375 px in en and pl; screenshot at 375 px.

## Test plan
- A test per acceptance criterion; each fails without the fix.
