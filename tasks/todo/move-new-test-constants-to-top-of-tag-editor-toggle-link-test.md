---
ui_principle: Testing
adr: []
findings: []
severity: low
priority: P3
---

# Move new test constants to top of tag editor toggle link test

## Problem
New constants sit mid-file in `tests/ui/test_0051_tag_editor_toggle_link.py`.

## Evidence
- Non-blocking note from the reviews of batch tag-popover-ui (`tasks/done/tag-popover-ui/reviews/`).

## Acceptance criteria
- [ ] All module constants are at the top of the file; tests stay green.

## Test plan
- Run the affected test file alone; backend `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`.
