---
ui_principle: Testing
adr: []
findings: []
severity: low
priority: P3
---

# Test the failed-save toast dismiss by close click and with small fake clock steps

## Problem
The new timer test covers only Escape and advances the fake clock in 10 s steps. It should also cover the close click and small steps. Low priority.

## Evidence
- Code review of toast-focus-and-phone-wait.

## Acceptance criteria
- [ ] The problem above is fixed and a test fails without the fix.

## Test plan
- A test per acceptance criterion; each fails without the fix.
