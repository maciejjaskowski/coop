# Code review 2 - sticky-thread-header-and-toc-scroll-spy (ad0a931 on b8fbf16)

Verdict: APPROVED

Checks: `.venv/bin/python -m pytest -q -p no:tach` gives 276 passed, 1 skipped, 7 failed (all tests/test_token_usage.py, known sandbox failures). UI tests (-m ui) not run: playwright missing in this venv, so they are not verified by me. Template version tag is 57.

## Round-1 items
1. Changelog: FIXED. v55 (drafts, ADR 0052) restored; order is now v54, v55, v56, v57 at the end of the comment block (doc.html ~539-565); v56 text updated to "html scroll-padding-top".
2. Changelog and ui-inventory wording of the spy line: FIXED (max(thread bar bottom, pinned note bottom) + SCROLL_SPY_MARGIN_PX; matches `findCurrentSectionId()`).
3. Bare `16` in test: FIXED (`SCROLL_SPY_MARGIN_PX`, passed as JS argument).
4. Magic numbers in tests: FIXED (`COMMENT_BOX_MAX_HEIGHT_PX`, `PINNED_EXPANDED_MIN_HEIGHT_PX`, `SUB_PIXEL_TOLERANCE_PX`, `MID_SCROLL_FRACTION`, the 600 ms wait replaced by `wait_until_scroll_settled`). Remaining bare `1` in `scroll_to_fraction(page, 1)` is acceptable.
5. Unused `NARROW_VIEWPORT`: removed.
6. (low) `0.5rem` named `--compact-card-padding`. The 56 px duplication across docs/test is accepted.
7. (low) `updateScrollSpy({force})` returns early when the section is unchanged; `renderToc` forces; resize now uses the shared rAF `scheduleScrollSpy`. Correct. `currentSectionId` is only set after the early-return check, so first run (null) always renders.
8, 9, 10: ui-inventory cross-references `--sticky-clearance` and the stacking; no code comments added in JS, CSS or tests.

## New code checks
- Constants named: `MARKDOWN_BLOCK_PREFIX`, `MARKDOWN_LINK`, `MARKDOWN_INLINE_MARKER`, `MARKDOWN_HEADING`, `SCROLL_BOTTOM_EPSILON_PX`. No stale `SHARED_NOTE_PURPOSE_MARKUP` or `scroll-margin` references (only the changelog sentence that says it was replaced).
- `cleanMarkdownLine`/`firstNoteLine`/`purposeLineOf` are pure string helpers; output goes through `textContent` or `escapeHtml`. No new raw `innerHTML` of user text.
- `restoreDrafts` open-on-restore is covered by a test and persisted through the existing `toggle` handler.
- Docs in sync: prd 4.2.15, ui-inventory (thread bar, scroll-spy, defaults, pinned note), task file "Review 1 fixes".

## Nits (not blocking)
- tests/ui/test_sticky_thread_header_and_toc_scroll_spy.py ~296: three blank lines before `SHORT_TAIL_TITLE` (should be two).
- prd.md 4.2.15 purpose sentence is one very long line; fine but could be split.
