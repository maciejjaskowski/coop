---
ui_principle: Testing
adr: []
findings: []
severity: low
priority: P2
---

# Wait for collapse transition before asserting visibility in phone width test

## Problem
The phone-width test asserts visibility of the thread list right after the click, without waiting for the collapse transition to end. It can be flaky under load.

## Evidence
- Review of align-phone-breakpoint-js-with-tailwind-max-md, note 3.

## Acceptance criteria
- [ ] The test in `tests/ui/test_landing_page_phone_width.py` waits for the transition end (or an explicit state) before asserting.
- [ ] The file passes 5 runs in a row under load.

## Test plan
- Run the affected test file alone; backend `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`.

## Implementation
Changed `test_the_list_can_be_reopened_from_an_open_thread_on_a_phone` in `tests/ui/test_landing_page_phone_width.py`. After the toggle click it now waits until the left pane has no running animations (`getAnimations().length === 0`, constant `TRANSITIONS_DONE_SCRIPT`) before it asserts visibility and width. The other tests in the file assert the collapsed state, which is `display: none` and has no transition.

Tests run: the file alone, 5 runs in a row, 12 passed each time. I did not put the machine under artificial load. A timing wait cannot fail on a mutation: I did not mutate it.

Open questions: none. Known limitation: the `hidden` class gives `display: none`, so on reopen the browser may start no width transition and the wait can return at once. It is a safe guard, not a measured fix.

## Review
- Feature review: round 1 APPROVED. Code review: round 1 APPROVED. UI review: N/A (tests only).
- Outcome: merged with batch test-tidy-2. Reports in `tasks/done/test-tidy-2/reviews/`.
