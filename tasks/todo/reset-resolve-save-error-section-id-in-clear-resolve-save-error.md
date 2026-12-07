---
ui_principle: No surprises
adr: []
findings: []
severity: low
priority: P3
---

# Reset the section id in clearResolveSaveError

## Problem
clearResolveSaveError() does not reset the remembered section id, so a later stop-failed message (no section) could move focus to a stale section.

## Evidence
- Review of toast-focus-and-phone-wait.

## Acceptance criteria
- [ ] The problem above is fixed and a test fails without the fix.

## Test plan
- A test per acceptance criterion; each fails without the fix.
