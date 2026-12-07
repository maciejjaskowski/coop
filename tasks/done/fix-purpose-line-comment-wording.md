---
ui_principle: Clean slate
adr: none
severity: low
---

# Fix the stale comment about the purpose line in doc.html

## Problem
The comment at about line 540 of `_template/doc.html` says the purpose is the "first non-empty line of the shared note". The code (`purposeLineOf()`) takes the first non-empty, non-heading line.

## Acceptance criteria
- [ ] The comment says "first non-heading line of the shared note".
- [ ] No behaviour change.

## Notes
- Evidence: feature review 1 of `document-thread-purpose-convention`.

## Implementation
- Changed the comment in `_template/doc.html` (v54 note): "first non-empty line" is now "first non-heading line" of the shared note.
- Bumped template version 75 to 76 and added a v76 changelog line. No behaviour change.
- Tests: backend suite `.venv/bin/python -m pytest -q -p no:tach`: 359 passed, 1 skipped.
- Open questions: none. Known limitations: none.

## Review
Round 1 (commit 9338341): feature APPROVED, code APPROVED, UI N/A (comment-only change). No findings that block; note: if a note has only headings the code falls back to the first heading, the comment does not say so (too small to block). Reports in `tasks/done/fix-purpose-line-comment-wording/reviews/`.
Evidence: backend suite 359 passed, 1 skipped; no behaviour change.
Merge: template v76 kept (upgrade was at v75, so max+1).
Follow-ups: none.
