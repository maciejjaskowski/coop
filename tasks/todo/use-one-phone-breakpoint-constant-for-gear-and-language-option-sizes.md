---
ui_principle: View Utilization
adr: []
findings: []
severity: low
priority: P3
---

# Use one phone breakpoint constant for gear and language option sizes

## Problem
The gear button and the language options repeat the `max-[768px]` classes. The number 768 exists in several places.

## Evidence
- Code review of index-phone-and-i18n-polish, nit.

## Acceptance criteria
- [ ] The touch target width of the gear and the language options is defined in one place.
- [ ] UI tests for the 44 px and 32 px sizes still pass.

## Test plan
- Run the affected test file alone; backend `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`.
