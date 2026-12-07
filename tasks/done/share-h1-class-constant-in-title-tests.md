---
ui_principle: Maintainability
adr: []
findings: []
severity: low
---

# Share the h1 class string between the title tests

## Problem
The page <h1> class string is written out in `tests/test_escape_doc_title.py` and `tests/test_harden_doc_page_placeholder_substitution.py`. A change to the classes needs two test edits.

## Evidence
- Code review of fix-long-title-overflow-and-doc-list-clipping (non-blocking).

## Acceptance criteria
- [ ] One shared constant holds the h1 class string.
- [ ] Both tests use it.

## Test plan
- Run both test files.

## Implementation
- Added `TITLE_H1_CLASS` constant and a `title_h1_class` fixture in `tests/conftest.py`.
- `tests/test_escape_doc_title.py` and `tests/test_harden_doc_page_placeholder_substitution.py` take the fixture instead of writing the class string.
- Tests run: both files with pytest, 6 passed. No browser change.
- Open questions: none. Known limitations: the `page_for` helper is still duplicated in both files (out of scope).

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (no markup change; `review-ui-1.md` says nothing to review). No round 2. Reports in `tasks/done/share-h1-class-constant-in-title-tests/reviews/`.
Merge: `upgrade` merged into the branch with no conflicts. No template change, so the `_template/doc.html` header stays at v97.
Follow-up: `dedupe-page-for-helper-in-title-tests`.
