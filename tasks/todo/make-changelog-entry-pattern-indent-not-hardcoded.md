---
ui_principle: Clean slate
adr: []
findings: []
severity: low
priority: P3
---

# Make CHANGELOG_ENTRY_PATTERN indent not hardcoded

## Problem
CHANGELOG_ENTRY_PATTERN hardcodes five spaces of indent (low finding, code review 1 of docs-and-guards).

## Acceptance criteria
- [ ] The pattern accepts any indent the template uses.

## Test plan
- A test per acceptance criterion; each fails without the fix.
