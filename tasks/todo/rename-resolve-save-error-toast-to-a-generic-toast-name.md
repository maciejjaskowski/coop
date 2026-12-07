---
ui_principle: Consistency
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
priority: P3
---

# Rename the reused resolve-save-error toast to a generic name

## Problem
A failed listener stop reuses `#resolve-save-error` and `setResolveSaveError`; the name no longer says what the element does.

## Evidence
- Follow-up from code review 1 of listener-stop-ux (finding 1).

## Acceptance criteria
- [ ] The toast element and its setter have a generic name; the tests and `agents/ui-inventory.md` use it.

## Test plan
- A test per acceptance criterion; each fails without the fix.
