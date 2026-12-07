---
ui_principle: Consistency
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
priority: P3
---

# Extract the long contentBottom one-liner into a named helper

## Problem
The `contentBottom` expression in `updateListenersMoreHint` is a long one-liner.

## Evidence
- Follow-up from code review 2 of listener-stop-ux (finding 6).

## Acceptance criteria
- [ ] A named helper computes the content bottom; behaviour and tests unchanged.

## Test plan
- A test per acceptance criterion; each fails without the fix.
