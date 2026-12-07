# UI review, round 4: sensitive-mode-keeps-drafts-in-memory (commit 83c540c)

Verdict: APPROVED (one non-blocking note, N1)

Method: Chrome via Playwright. Throwaway hubs 8311 (mode ON), 8312 (INTERACTIVE_DOCS_SENSITIVE=0), 8313 (upgrade baseline, b98142b). Stopped by PID. Hub 8161 not touched. Widths 1440, 1280, 768, 375 (plus 320 and 280). Titles: short ("Plan", 4 chars), 3 lines (275 chars, 3 lines at 1440/1280/768), 200 chars (2 lines at 1440/1280/768, 7 lines at 375). All 36 `review-ui-4-*` screenshots in this folder were viewed (ON all 12 + extras, OFF 12 sampled by DOM data and 2 viewed, base 12 DOM data).
Not done: the pytest `test_empty_default_sections_start_collapsed_and_first_real_section_is_near_top` was not run (the worktree venv has no playwright). I measured the same quantity instead (see below).

## What was checked

| Check | Result |
|---|---|
| Note visible without hover | PASS in all 12 ON cases and at 320/280. `scrollWidth == clientWidth == 231 px` everywhere: the line is never truncated, the full sentence "Sensitive mode: unsent text is not saved." is always readable. The truncate class only acts below about 232 px of free width, not reached on any laptop or phone width tested. |
| Understandable at first glance | PASS. The visible sentence says what happens (unsent text is not saved) and is next to the amber "Sensitive information" badge. |
| No overlap or push of badge, search, buttons | PASS. Bounding boxes: note never intersects badge, search, "Hide contents" or status. At 768 and 375 the note and the search box are on different rows (note y 74-90 vs search y 100). Note sits right of the badge at 1440, 1280, 768; wraps below it at 375 (left 24, y 100) with "live - v4" to its right. |
| No horizontal scroll | PASS in all cases. |
| Send button in viewport | PASS in all 12 cases (e.g. 375 long title: Send at y 720-758, viewport 800; 375 three-line: 776-814 of 800). Same position as OFF mode plus a few px, see below. |
| Mode OFF: no trace | PASS. Badge and note `display:none`, empty text, empty title in all 12 cases. Positions of search/status match baseline. |
| Split-pane iframe (`/?doc=slug`, 1440) | PASS. Note visible in the iframe, full text, 231/231 px, `review-ui-4-on-splitpane-1440.png`. |
| Tooltip text | PASS. `title` on the note equals the full hint: "Sensitive mode: text you type and messages that are not sent yet are kept in memory only. They are not saved, and they are lost if you reload, close the tab or switch to another thread." (Native tooltips do not render in headless Chrome, so checked in the DOM.) |

## First real section top ("Looks good"), 1280x720 (test limit 400 px)

| Case | Top, mode ON | Top, mode OFF | Upgrade baseline (badge, no note) |
|---|---|---|---|
| short title | 389 | 389 | 389 |
| 3-line title | 477 | 477 | 477 |
| 200-char title | 477 | 477 | 477 |

Unchanged (0 px) at 1280. At 1440: 389 / 477 / 449 in all three modes, also identical. The note adds no height on the desktop title row, so the test limit (400) holds with 11 px spare for the short-title case.
Small deltas outside the test: at 375 short title the section starts at 617 (ON) vs 597 (baseline), +20 px, because the note wraps to its own line there (same as the old badge-only layout plus one 16 px line). At 768 short title 421 vs 389, +32 px (the search box drops to a second row because badge+note+status are wider). Both acceptable.

## Findings

None blocking.

N1 (low, cosmetic, not blocking): at 768 with a short title the search box wraps under the note (row 2, right aligned) while a 3-line title does not push it further. This is the normal wrap of the existing flex row, not a regression of this change; the hint is fully readable. No action.

N2 (pre-existing, not part of this task): in the split pane the "Sensitive information" badge in the hub sidebar header crowds the "Interactive docs" title and "New agent? Get protocol" text (`review-ui-4-on-splitpane-1440.png`, top left). Existing at upgrade baseline; could be a separate small task.

Earlier rounds: F1/F2 fixed, F3 accepted as follow-up; N1 from round 3 (note scrolls away in a long thread) still stands as a possible later improvement.

## Screenshots (this folder)
`review-ui-4-on-{short,three,long}-{1440,1280,768,375}.png`, `review-ui-4-on-short-{320,280}.png`, `review-ui-4-on-splitpane-1440.png`, `review-ui-4-off-*`, `review-ui-4-base-*-{1280,375}`.
