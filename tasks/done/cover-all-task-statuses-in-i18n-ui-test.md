---
ui_principle: Consistency
adr: [adr/0054-full-i18n-message-catalog.md]
findings: []
severity: low
priority: P2
---

# Cover all four task statuses in the i18n UI test

## Problem
The tasks widget test in `tests/ui/test_0054_static_chrome_strings.py` renders only 2 of the 4 task statuses. A missing or wrong `tasks.status.*` key for the other two would pass unnoticed.

## Evidence
- UI and code review of i18n-move-static-chrome-strings (non-blocking).

## Acceptance criteria
- [ ] The test renders all four statuses in `pl` and in `en` and checks each label.
- [ ] The test fails when one `tasks.status.*` key is removed from a catalog.

## Test plan
- UI test: seed tasks in all four statuses; switch language; check the labels.

## Implementation
- Test file: `tests/ui/test_0054_static_chrome_strings.py` only. `SAMPLE_TASKS` now holds all four statuses (`new`, `in-progress`, `review`, `done`). The widget test checks the summary line and the exact ordered badge labels (`#toc-tasks li span.rounded-full`) in `pl` (Nowe, W toku, Do przeglądu, Gotowe) and, after the switch, in `en` (New, In progress, Review, Done).
- Tests run: file passed 2 times (16 passed each). Mutation on a copy of `_template/doc.html`: deleting `tasks.status.review` from the `en` catalog and from the `pl` catalog each fails the widget test (2/2 runs each).
- Limits: the test feeds tasks to `renderTasksWidget` directly, as before; it does not go through `/api/tasks` polling.

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (test only). No findings; no rework. Batch `ui-test-hardening` (four tasks, one branch). The reviewer reports were not found on disk at merge time, so `tasks/done/ui-test-hardening/reviews/` holds no report files.
Merge: `upgrade` merged into the branch with no conflicts. No template change, so no version renumber.
