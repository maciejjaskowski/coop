---
ui_principle: Documentation
adr: []
findings: []
severity: low
priority: P2
---

# Wrap long phone layout bullet in ui inventory

## Problem
One bullet about the phone layout in `agents/ui-inventory.md` is a single very long line and is hard to read and review.

## Evidence
- Review of align-phone-breakpoint-js-with-tailwind-max-md, note 2.

## Acceptance criteria
- [ ] The bullet is wrapped or split in shorter lines, with no change of meaning.
- [ ] No other text in the file changes.

## Test plan
- Run the affected test file alone; backend `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`.

## Implementation
- `agents/ui-inventory.md`: the first line of the "Phone layout" bullet (section 1.1) is wrapped in three lines of at most 85 columns. The words are the same; no other line of the file changed.
- Tests run: `tests/test_0017_sent_comment_documentation_is_wrapped.py` (5 passed); backend suite at the end of the batch.
- Open questions: none. Known limits: other long lines of the file (25, 26, 206, 510 and more) are out of scope.

## Review
- Round 1: feature review APPROVED, code review APPROVED (no UI change, so UI review covered the batch only). No findings.
- Outcome: merged into upgrade in batch ui-polish-and-i18n-sync. Reports: `tasks/done/ui-polish-and-i18n-sync/reviews/`.
