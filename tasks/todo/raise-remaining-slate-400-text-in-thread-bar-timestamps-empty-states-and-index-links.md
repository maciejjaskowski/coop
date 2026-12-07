---
ui_principle: Contrast
adr: []
findings: []
severity: low
priority: P3
---

# Raise remaining slate 400 text in thread bar timestamps empty states and index links

## Problem
After raise-remaining-slate-400-text-contrast, some text is still `text-slate-400` (below 4.5:1 on white): thread bar timestamps, empty-state captions and index page links.

## Evidence
- Round 1 reviews of raise-remaining-slate-400-text-contrast (scope was the controls named in the task).

## Acceptance criteria
- [ ] Each remaining slate-400 text is slate-500 or darker (at least 4.5:1 on its background), or a note says why it is exempt.
- [ ] The contrast test covers the new elements.
- [ ] Template version bumped and changelog entry added.

## Test plan
- Run the affected test file alone; backend `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`.
