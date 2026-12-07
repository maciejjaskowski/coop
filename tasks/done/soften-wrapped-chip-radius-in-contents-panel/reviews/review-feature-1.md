# Feature review 1: soften-wrapped-chip-radius-in-contents-panel (commit 0960446)

Verdict: APPROVED (one low non-blocking note).

## Acceptance criteria
- Wrapped chip is a rounded rectangle at 375/768/1440 px: holds. The 1440 px screenshot shows the 6-line tag chip in the contents panel as a rounded rectangle (10 px radius). Computed radius is 10 px at all three widths.
- Single-line chip same as before: holds. `.toc-chip` sets line-height 1.25rem (the former inherited value) and radius half of it, so a one-line chip is 20 px high with a 10 px radius, a pill. The test asserts radius >= height/2 for `short`.
- pl/en: chip class and radius do not depend on language. Status chips are `whitespace-nowrap`, so they never wrap. Silent-status chip too. Tag chips (`break-all`, `max-w-full`) are the only ones that wrap; they carry `.toc-chip`.

## Red-first and mutations (on `git archive` copies in $TMPDIR; worktree untouched)
- Restore `rounded-full` on chips: 3 failed (`9999 <= 10`). Test is red without the fix.
- Radius 9999px: 3 failed.
- Radius 2px: only the 1440 px case failed.
- Tag chip without `.toc-chip`: only the 1440 px case failed.
- Run on the worktree: 3 passed.

## 375/768 px question
The contents panel is hidden below 1280 px. There the `short` chip has height 0, so `short.radius >= short.height/2` is vacuous; the wrapped-radius assertion is still real (computed style on a hidden node). The 375/768 screenshots show no chip. Judgement: acceptable. A user cannot see the panel there, and the wrapped-height and pill checks run where it is visible (1440). The real guard for "wrapped" is the 1440 case, and mutations are caught there.

## Notes (non-blocking)
1. The section-header tag chips in the document body (`rounded-full`, visible in the 1440 screenshot, wrapped to 2 lines) still use the pill radius. Out of scope for this task (contents panel only); consider a follow-up task.
2. No test for a wrapped status chip: not reachable (nowrap).
3. Template version v92 vs upgrade max: non-blocking per brief.
