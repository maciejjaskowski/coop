# Feature review, round 1: fix-send-button-clipped-at-375

Commit d5e1fd2. Verdict: APPROVED

## Verification (independent)
- Current code: `tests/ui/test_send_button_visible_at_375.py` run in Chrome via Playwright (the `hub` fixture starts a throwaway uvicorn hub on an ephemeral port with a tmp data dir; 8123/8161 untouched): 3 passed.
- Fail-without-fix: copied the worktree to a scratch dir (worktree not edited), swapped `_template/doc.html` for the `65db335~1` version: 2 failed (Send right edge > 375; `#columns` scrollWidth 352 vs clientWidth 263), 1 passed. Claim confirmed.
- Bug really gone: 65db335 diff to `_template/doc.html` caps the column min-width floor at `min(<floor>,100%)`; the 375 screenshot shows the layout fitting the viewport.

## Acceptance criteria
- Send fully visible at 375 in every comment box: holds (test checks every visible Send button, 3 sections).
- No page horizontal overflow: holds (`documentElement` scrollWidth == clientWidth, plus `#columns` row).
- 768+ unchanged: holds, no template change in this commit.

## Test quality
- Meaningful: 2 of 3 tests fail on the old template.
- Minor note, not blocking: `test_page_does_not_overflow_horizontally` passes on the old template too (the `#columns` row scrolled internally), so it guards the criterion but not this regression. The other two cover it.
- Limitation documented: several columns each >= 100% wide still scroll the row by design.

## Closing with a test-only change
Appropriate. The bug was fixed earlier by another task; the regression tests lock the behavior and the task file records the cause. No template bump needed.

## Housekeeping
- Task moved todo -> review, prioritized.csv row removed, screenshots present.
- The only untracked file in the worktree is review-code-1.md (code reviewer's). I did not stage or commit.
