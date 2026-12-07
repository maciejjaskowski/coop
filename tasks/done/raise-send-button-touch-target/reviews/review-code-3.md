# Code review 3: raise-send-button-touch-target (commit 05c13e8)

Verdict: APPROVED

## Checks run
- UI file `tests/ui/test_send_button_layout.py`: 7 passed (sandbox disabled).
- Backend `.venv/bin/python -m pytest -q -p no:tach`: 321 passed, 1 skipped (sandbox disabled). Inside the sandbox 7 `tests/test_token_usage.py` tests fail with `PermissionError: Operation not permitted`. This is the sandbox network block, not the change.
- Mutation check (temp copy outside the worktree; worktree untouched): `max-md:min-` -> `max-lg:min-` in `_template/doc.html`. Result: `test_send_button_has_no_touch_minimum_from_the_first_wide_width[768]` FAILS, 6 others pass. The 1280 px test cannot see this mutation (1280 px is above the 1023 px `max-lg` limit). Accepted, as agreed.

## Verify list
1. Wide-side tests: PASS. `send_min_heights` reads `getComputedStyle(b).minHeight` for visible send buttons. Both 768 and 1280 px assert `== "auto"` (`NO_MIN_HEIGHT`). The old "follows the comment box" test and `SUBPIXEL_TOLERANCE_PX` are removed.
2. Open question: PASS. `tasks/review/raise-send-button-touch-target.md` has `## Open question` about "< 768 px" versus "<= 768 px". `agents/REVIEW_UI.md` is not changed by the task commits (`git diff 6d6abdc~1 05c13e8 -- agents/REVIEW_UI.md` is empty).
3. Comments and constants: PASS. The diff 894d871..05c13e8 outside `tasks/` touches only the test file. It adds no comments. The new constant `NO_MIN_HEIGHT` is named. No magic numbers.

## Round 2 findings
1. Wide-side gap: FIXED (see verify 1).
2. REVIEW_UI.md wording: RECORDED as an open question for the owner. Accepted.

No new findings.
