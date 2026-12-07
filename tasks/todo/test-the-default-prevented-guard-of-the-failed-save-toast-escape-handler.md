---
ui_principle: Testing
adr: []
findings: []
severity: low
priority: P3
---

# Test the defaultPrevented guard of the failed-save toast Escape handler

## Problem
The Escape handler ignores events that were already handled (defaultPrevented), but no test fails when that check is removed (mutant survived).

## Evidence
- Code review of toast-focus-and-phone-wait; mutation check of focus-and-escape-for-failed-save-toast.

## Acceptance criteria
- [ ] The problem above is fixed and a test fails without the fix.

## Test plan
- A test per acceptance criterion; each fails without the fix.
