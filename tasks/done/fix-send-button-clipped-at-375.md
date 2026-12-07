---
ui_principle: View Utilization
adr: []
findings: []
severity: low
---

# Send button clipped at 375 px wide

## Problem
At 375 px the Send button is clipped. The first column has `min-w-[22rem]`, which is wider than the viewport minus padding, so its right edge is cut. This exists before wave 2.

## Evidence
- `tasks/done/persist-drafts-across-reload/reviews/ui-review-restored-375.png`, `ui-review2-restored-375.png`; sticky thread header review shots at 375 in `tasks/done/sticky-thread-header-and-toc-scroll-spy/reviews/ui1/`.

## Acceptance criteria
- [ ] At 375 px wide, the Send button is fully visible and reachable in every comment box.
- [ ] The first column does not force horizontal overflow of the page (`scrollWidth == clientWidth`).
- [ ] Layouts at 768 and above do not change.

## Test plan
- UI suite: at 375x800, assert the Send button right edge is at most the viewport width and the page has no horizontal overflow.

## Notes
- Likely fix: `min-w-0` or `min-w-[min(22rem,100%)]` on the first column. Check wide-screen-utilization for overlap.

## Implementation
- No template change was needed: the clipping was already removed by task `change-markers-and-reply-evidence` (commit 65db335, template v59). It caps each column's min-width at `min(<level min-width>, 100%)` in `updateColumnHeader`, so the 22rem floor no longer exceeds the row at 375 px. Template version is therefore not bumped (no behavior change).
- Added `tests/ui/test_send_button_visible_at_375.py` (3 tests, 375x800, doc with 3 sections): every visible Send button right edge <= viewport width; page `scrollWidth == clientWidth`; `#columns` row `scrollWidth == clientWidth`.
- Fail-without-fix: with `_template/doc.html` swapped for the pre-65db335 version, 2 of 3 tests fail; with the current file all 3 pass.
- Manual check at 375 and 1440 (throwaway hub, port 8202): Send right edge 298 px of 375, no horizontal overflow, also with 300-char `pre` and wide table content. Screenshots in `screenshots/send-button-375.png` and `send-button-1440.png`.
- Note: `test_page_does_not_overflow_horizontally` also passes on the old template (the row scrolls inside itself), so it does not catch this regression; it is kept as a guard for the acceptance criterion. The other two tests fail on the old template.
- 768+ layouts: no code change, so unchanged.
- Limitation: with several columns each at least 100% wide, the `#columns` row still scrolls horizontally by design; the test covers the single-column default.

## Review
Round 1: feature reviewer APPROVED; code reviewer APPROVED with nits (fixed in 297252a: constants moved up, `DOC_TITLE` named); UI reviewer APPROVED (12 screenshots at 375, 768 and 1440 px, 1 and 2 columns). Reports in `tasks/done/fix-send-button-clipped-at-375/reviews/`, screenshots in `tasks/done/fix-send-button-clipped-at-375/`.
- This commit is test-only. The clipping was already fixed by 65db335 (task `change-markers-and-reply-evidence`); this task adds regression tests that lock the behavior. No template change, no version bump.
- Non-blocking notes: `test_page_does_not_overflow_horizontally` also passes on the old template (only the other two tests fail without the fix). A very wide unbreakable table still makes `#columns` scroll sideways (follow-up `contain-wide-content-in-columns-row`). Send button is 66x38 px, below 44 px (follow-up `raise-send-button-touch-target`). Seeding loop and `COMMENT_BOX` are duplicated across UI tests (follow-up `share-ui-test-seeding-helpers`). Test 1 checks only the right edge, not `left >= 0`.
- Before the merge, `upgrade` was merged into the task branch (36eafab). `tasks/prioritized.csv` conflict resolved: this task and `set-default-history-limit-200` (already done on `upgrade`) removed, all other lines from both sides kept. The new test uses no old underscore storage names.
- Merged into `upgrade` with `--no-ff` (03f5330).
