---
ui_principle: Consistency
adr: []
findings: []
severity: low
---

# name-the-chrome-title-literal-in-index-page-chrome-test

## Problem
`tests/ui/test_0054_index_page_chrome.py` repeats the title literal "Chrome". Found in the review of localize-index-page-chrome-in-pl (non-blocking nit).

## Acceptance criteria
- [ ] The repeated literal is one named constant.

## Test plan
- Run the named test file alone.

## Implementation
- The repeated "Chrome" title is now CHROME_DOC_TITLE.
- Tests: file run alone: 3 passed. Mutation (archive copy): value "" -> 3 fail; value "A" -> pass (the title text is not asserted, so only a valid title is required).
- Open questions: none. Limits: none.

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (test/script only, no product or template change). Findings low and non-blocking; filed as follow-up `tidy-test-hygiene-nits`. Reports (batch-level) in `tasks/done/test-hygiene/reviews/`.
Merge: `upgrade` merged into the branch with no conflicts.
