---
ui_principle: No surprises
adr: []
findings: []
severity: low
priority: P3
---

# Keep tag popover off its own button when neither side has room

## Problem
When neither side of the +tag button has room, the popover can overlap its own button.

## Evidence
- Non-blocking note from the reviews of batch tag-popover-ui (`tasks/done/tag-popover-ui/reviews/`).

## Acceptance criteria
- [ ] The popover never covers its own +tag button, also when neither side has room.

## Test plan
- Run the affected test file alone; backend `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`.
