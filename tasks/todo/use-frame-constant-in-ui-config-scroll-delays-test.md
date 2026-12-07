---
ui_principle: Clean slate
adr: []
findings: []
severity: low
priority: P3
---

# Use FRAME constant in the UI config scroll delays test

## Problem
The UI test repeats #doc-frame instead of using the FRAME constant (low finding, code review 1 of docs-and-guards).

## Acceptance criteria
- [ ] The test uses FRAME.

## Test plan
- A test per acceptance criterion; each fails without the fix.
