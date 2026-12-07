---
ui_principle: Testing
adr: []
findings: []
severity: low
priority: P2
---

# Assert post status in page for fixture

## Problem
The `page_for` fixture in `tests/conftest.py` does not assert the POST status. A failed create shows later as a KeyError.

## Evidence
- Code review of dedupe-page-for-helper-in-title-tests, non-blocking note 1.

## Acceptance criteria
- [ ] The fixture asserts a 2xx status of the create request with the response text in the message.
- [ ] Existing tests stay green.

## Test plan
- Run the affected test file alone; backend `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`.

## Implementation
- Changed `page_for` in `tests/conftest.py`: it asserts `created.is_success` with the response text as the message before reading the slug.
- Tests: `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`, 632 passed (one earlier run showed unrelated errors, 2 failed and 64 errors, while another process ran; a rerun was green). Mutation (archive copy): a create route that always returns 400 makes `tests/test_escape_doc_title.py` fail twice with `AssertionError: {"error":"title must be a non-empty string"}` instead of a KeyError.
- Open questions: none.
- Limits: `page_for` has no test of its own; the mutation check ran through its existing users.

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (tests only, no markup). Reports in `tasks/done/ui-test-gaps/reviews/`.
Outcome: APPROVED in round 1 (batch `ui-test-gaps`, 5 tasks). No nits.
Merge: `upgrade` merged into the branch; CSV regenerated.
