---
ui_principle: No lost communication
adr: []
findings: []
severity: low
priority: P3
---

# Return focus to the thread-bar stop button when the stop-failed toast is dismissed

## Problem
A stop-failed message has no section, so dismissing it leaves focus on BODY. Focus should go back to the thread-bar stop button.

## Evidence
- Open question of focus-and-escape-for-failed-save-toast.

## Acceptance criteria
- [ ] The problem above is fixed and a test fails without the fix.

## Test plan
- A test per acceptance criterion; each fails without the fix.
