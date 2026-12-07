---
ui_principle: No surprises
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
priority: P3
---

# Failed-stop toast covers lower controls at 375 px

## Problem
At 375 px the failed-stop toast covers lower controls for up to 8 s.

## Evidence
- Follow-up from UI review 1 and 2 of listener-stop-ux (finding 2).

## Acceptance criteria
- [ ] The toast does not cover a control the user needs next, or the user can dismiss it with one tap at 44 px; screenshot at 375 px.

## Test plan
- A test per acceptance criterion; each fails without the fix.
