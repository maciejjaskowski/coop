---
ui_principle: Testing
adr: []
findings: []
severity: low
priority: P2
---

# Wait for visible left pane width after reopen in phone width test

## Problem
The phone-width reopen test waits with `getAnimations().length === 0`. That can be true before the transition starts, so the wait can return at once and the test can stay flaky.

## Evidence
- Review of test-tidy-2, task wait-for-collapse-transition-before-asserting-visibility-in-phone-width-test.

## Acceptance criteria
- [ ] The test in `tests/ui/test_landing_page_phone_width.py` uses `wait_for_selector(LEFT_PANE, state="visible")` and then `wait_for_function` that the pane width is greater than 0.
- [ ] The `getAnimations` wait is removed.
- [ ] The file passes 5 runs in a row.

## Test plan
- Run the affected test file alone.

## Implementation
- `tests/ui/test_landing_page_phone_width.py`: the reopen test now waits with `wait_for_selector(LEFT_PANE, state="visible")` and then `wait_for_function` (`PANE_HAS_WIDTH_SCRIPT`, width greater than 0). The `getAnimations` wait and `TRANSITIONS_DONE_SCRIPT` are removed. No template change.
- Tests run: the file passed 5 runs in a row (12 passed each). Backend and scripts suites and `tach check` were green on the first commit of this batch (same tree apart from this file).
- Not mutation-testable: the 5 runs are green both with and without the old wait, since the flake is timing dependent and has no deterministic mutant.
- Open questions: none. Limitations: a flake cannot be proven fixed by 5 runs.

## Review
- Feature review: round 1 and round 2 APPROVED.
- Code review: round 1 CHANGES REQUESTED (batch rework), round 2 APPROVED.
- UI review: no markup change; UI rounds covered the toast task of the batch (round 2 APPROVED).
- Follow-ups: none for this task.
- Outcome: merged unchanged (no template change). Reports in `tasks/done/toast-focus-and-phone-wait/reviews/`.
