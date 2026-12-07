---
ui_principle: No surprises
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
priority: P3
---

# Add a test for the hint recheck on window resize

## Problem
`updateListenersMoreHint()` is rechecked on window resize, but no test fails when that listener is removed (only the render-time recheck is mutation-killed).

## Evidence
- Follow-up from feature review 1 of listener-stop-ux (finding 4).

## Acceptance criteria
- [ ] A test resizes the window across 375 and 1440 px and checks the hint; it fails when the resize listener is removed.

## Test plan
- A test per acceptance criterion; each fails without the fix.
