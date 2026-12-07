---
ui_principle: View Utilization
adr: []
findings: []
severity: low
priority: P3
---

# Align column two offset after spanning pre block

## Problem
In two-column prose, after a spanning block such as a `pre`, column two starts at a different offset than column one.

## Evidence
- UI review 2 of use-card-width-beside-prose-at-wide-screens (non-blocking note).

## Acceptance criteria
- [ ] After a spanning block both columns start at the same top offset.
- [ ] Checked at 1536, 1920 and 2560 px with a screenshot.

## Test plan
- Run the affected test file alone; backend `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`.
