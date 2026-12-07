---
ui_principle: Consistency
adr: []
findings: []
severity: low
---

# fix-failed-save-message-test-for-dismiss-button-text

## Problem
`tests/ui/test_0053_resolve_section_action.py::test_failed_save_shows_a_status_message_naming_the_section_adr_0053` fails on plain upgrade: the status message now includes the dismiss "x" from the dismiss-failed-save-toast task.

## Acceptance criteria
- [ ] The test passes and still checks that the message names the section.

## Test plan
- Run the named test file alone.

## Implementation
- The failed-save test now reads the message text from the `#resolve-save-error > span` (SAVE_ERROR_TEXT), not the whole toast that also holds the dismiss button. It still checks the section title and the catalog text.
- Tests: tests/ui/test_0053_resolve_section_action.py run alone: 20 passed. Mutation (archive copy, twice): selector back to the whole toast, and a wrong expected title -> the test fails.
- Open questions: none. Limits: none.

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (test/script only, no product or template change). Findings low and non-blocking; filed as follow-up `tidy-test-hygiene-nits`. Reports (batch-level) in `tasks/done/test-hygiene/reviews/`.
Merge: `upgrade` merged into the branch with no conflicts.
