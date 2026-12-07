---
ui_principle: No lost communication
adr: []
findings: []
severity: low
priority: P3
---

# Keep the failed-save toast timer held when a new message arrives while hovered or focused

## Problem
When a new message replaces the toast while it is hovered or has focus, the auto-dismiss timer starts again although the hold should stay.

## Evidence
- UI review of toast-focus-and-phone-wait.

## Acceptance criteria
- [ ] The problem above is fixed and a test fails without the fix.

## Test plan
- A test per acceptance criterion; each fails without the fix.
