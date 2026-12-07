---
ui_principle: Readability
adr: [adr/0017-optimistic-client-side-echo.md]
findings: []
severity: low
---

# Rename PAGE_BACKGROUND_CHANNEL in the sent-comment time-limit test

## Problem
In tests/ui/test_0017_sent_comment_has_no_time_limit.py, linear() divides by PAGE_BACKGROUND_CHANNEL, which is really the maximum channel value (255) and also happens to be the white page background. Use MAX_CHANNEL, or keep two constants.

## Acceptance criteria
- [ ] The constant name says what it is; the test still passes.

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation
- Added MAX_CHANNEL = 255 for the linear() divisor; PAGE_BACKGROUND_CHANNEL = MAX_CHANNEL stays for the white page background (two constants).
- Tests: file run alone: 6 passed. Mutation (archive copy, MAX_CHANNEL 100 and 128): the 2 contrast tests fail.
- Open questions: none. Limits: none.

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (test/script only, no product or template change). Findings low and non-blocking; filed as follow-up `tidy-test-hygiene-nits`. Reports (batch-level) in `tasks/done/test-hygiene/reviews/`.
Merge: `upgrade` merged into the branch with no conflicts.
