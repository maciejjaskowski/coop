---
ui_principle: Testing
adr: []
findings: []
severity: low
priority: P3
---

# Trim slow tag button contrast test

## Problem
`tests/ui/test_0051_tag_button_contrast.py` takes about 100 s (36 browser cases), long for one UI file.

## Evidence
- Non-blocking note from the reviews of batch tag-popover-ui (`tasks/done/tag-popover-ui/reviews/`).

## Acceptance criteria
- [ ] The file runs clearly faster with the same mutation coverage.

## Test plan
- Run the affected test file alone; backend `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`.
