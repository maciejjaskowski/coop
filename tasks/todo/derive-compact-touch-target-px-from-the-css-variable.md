---
ui_principle: Consistency
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
priority: P3
---

# COMPACT_TOUCH_TARGET_PX duplicates the CSS variable

## Problem
The JS constant `COMPACT_TOUCH_TARGET_PX` repeats the value of the CSS variable for the compact touch target.

## Evidence
- Follow-up from code review 1 of listener-stop-ux.

## Acceptance criteria
- [ ] The value has one source (read the CSS variable or share one definition).

## Test plan
- A test per acceptance criterion; each fails without the fix.
