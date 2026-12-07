---
ui_principle: Testing
adr: []
findings: []
severity: low
priority: P2
---

# Strengthen title placeholder not substituted with config test

## Problem
`test_title_placeholder_is_not_substituted_with_config` survived a mutation: it compares two counts that are both 0 when the page is wrong.

## Evidence
- Code review of dedupe-page-for-helper-in-title-tests (pre-existing weakness).

## Acceptance criteria
- [ ] The test asserts the literal placeholder is present in the page, and a positive count.
- [ ] The mutation that breaks substitution now fails the test.

## Test plan
- Run the affected test file alone; backend `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`.

## Implementation
Changed `test_title_placeholder_is_not_substituted_with_config` in `tests/test_harden_doc_page_placeholder_substitution.py`. It now asserts that the literal placeholder is in the page (count > 0), that the config JSON count equals the count of a plain-title page, and that this count is positive.

Tests run: the file, 4 passed. Mutation check, twice, in a temporary copy: replacing the one-pass regex substitution in `routes_docs.py` with sequential `str.replace` makes the test fail (and the literal-title test).

Open questions: none. Known limitations: none.

## Review
- Feature review: round 1 APPROVED. Code review: round 1 APPROVED. UI review: N/A (tests only).
- Outcome: merged with batch test-tidy-2. Reports in `tasks/done/test-tidy-2/reviews/`.
