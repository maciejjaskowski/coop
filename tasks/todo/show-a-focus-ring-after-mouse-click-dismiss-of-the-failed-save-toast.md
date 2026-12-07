---
ui_principle: No lost communication
adr: []
findings: []
severity: low
priority: P3
---

# Show a focus ring after mouse click dismiss of the failed-save toast

## Problem
After a pointer dismiss the browser :focus-visible heuristic hides the focus ring on the Resolve toggle, so the user cannot see where focus went. Low priority.

## Evidence
- UI review round 2 of toast-focus-and-phone-wait.

## Acceptance criteria
- [ ] The problem above is fixed and a test fails without the fix.

## Test plan
- A test per acceptance criterion; each fails without the fix.
