---
ui_principle: View Utilization
adr: []
findings: []
severity: low
priority: P2
---

# Strengthen resize tests so each fails without the listener

## Problem
3 of the 4 new resize tests in `tests/ui/test_landing_page_phone_width.py` also pass when the `resize` listener is removed. They do not prove the listener works.

## Evidence
- Code review of index-phone-and-i18n-polish, mutation check.

## Acceptance criteria
- [ ] Each of the 4 resize tests fails when the `resize` listener in `index.html` is disabled.
- [ ] Each test still passes with the listener in place, 3 runs in a row.

## Test plan
- Run the affected test file alone; backend `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`.

## Implementation
Changed `tests/ui/test_landing_page_phone_width.py`. The four resize tests now each need the `resize` listener:
- `test_the_list_collapses_and_reopens_when_the_window_crosses_the_breakpoint`: unchanged. It already failed without the listener.
- `test_the_list_returns_to_the_stored_choice_after_a_phone_resize`: opens a thread at phone width (the list is hidden by thread selection), then resizes to desktop and expects the list visible again.
- `test_the_list_opens_on_a_phone_resize_without_an_open_thread_when_the_reader_collapsed_it` (replaces `test_the_list_stays_open_on_a_phone_resize_without_an_open_thread`): the reader collapses the list at desktop width, then the phone resize must open it, and the return to desktop must collapse it again from the stored choice.
- `test_a_resize_inside_the_phone_layout_keeps_a_list_the_reader_reopened`: starts at desktop with a thread, the phone resize must hide the list, the reader reopens it, a resize inside the phone layout must keep it.

Tests run: the file alone, 3 runs in a row, 12 passed each time. Mutation check, twice, in a temporary copy: `addEventListener("resize"` changed to `addEventListener("resize-off"` in `index.html` makes 4 tests fail (the 3 changed ones plus the collapse test).

Open questions: the old test `test_the_list_stays_open_on_a_phone_resize_without_an_open_thread` is gone. Its behaviour (no thread: the phone resize keeps the list visible) is asserted inside the replacement test.
Known limitations: none.

## Review
- Feature review: round 1 APPROVED. Code review: round 1 APPROVED. UI review: N/A (tests only).
- Outcome: merged with batch test-tidy-2. Reports in `tasks/done/test-tidy-2/reviews/`.
