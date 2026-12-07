---
ui_principle: Consistency
adr: []
findings: []
severity: low
---

# add-ui-marker-to-test-0017-sent-comment-rendering

## Problem
`tests/ui/test_0017_sent_comment_rendering.py` has no `ui` marker, so `-m ui` deselects its 3 tests. They pass without `-m ui`.

## Acceptance criteria
- [ ] The file has the `ui` marker and `-m ui` selects its 3 tests.

## Test plan
- Run the named test file alone.

## Implementation
- Added `pytestmark = pytest.mark.ui` to tests/ui/test_0017_sent_comment_rendering.py.
- Tests: ran the file via scripts/ui_review_env.sh: 3 passed with -m ui. Mutation (archive copy, twice): without the marker `-m ui` deselects all 3.
- Open questions: none. Limits: none.

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (test/script only, no product or template change). Findings low and non-blocking; filed as follow-up `tidy-test-hygiene-nits`. Reports (batch-level) in `tasks/done/test-hygiene/reviews/`.
Merge: `upgrade` merged into the branch with no conflicts.
