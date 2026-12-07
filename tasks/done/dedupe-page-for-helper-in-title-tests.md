---
ui_principle: Maintainability
adr: []
findings: []
severity: low
---

# Dedupe the page_for helper in the title tests

## Problem
The `page_for` helper is written twice: in `tests/test_escape_doc_title.py` and in `tests/test_harden_doc_page_placeholder_substitution.py`. A change to it needs two edits.

## Evidence
Known limitation in the implementation of share-h1-class-constant-in-title-tests (see `tasks/done/share-h1-class-constant-in-title-tests.md`).

## Acceptance criteria
- [ ] One shared `page_for` helper (for example a fixture in `tests/conftest.py`).
- [ ] Both test files use it.

## Test plan
- Run both test files.

## Notes
- Non-blocking follow-up from the batch 22 merge.

## Implementation
- Added a `page_for` factory fixture in `tests/conftest.py` (creates a doc with the given title, returns the served `doc.html` text).
- Removed the duplicated `page_for` helper from `tests/test_escape_doc_title.py` and `tests/test_harden_doc_page_placeholder_substitution.py`; both now request the fixture.
- Tests run: `tests/test_escape_doc_title.py` (2 passed), `tests/test_harden_doc_page_placeholder_substitution.py` (4 passed).

## Review
- Round 1 (48d1cb3): feature and code APPROVED (UI N/A, test-only). Non-blocking: the `render` helper does not assert the POST status; `test_title_placeholder_is_not_substituted_with_config` survived a mutation (pre-existing weakness).
- Reports in `tasks/done/dedupe-page-for-helper-in-title-tests/reviews/`.
