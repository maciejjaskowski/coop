# UI review 1: contain-wide-content-in-columns-row (5a7df44)

Verdict: APPROVED

Method: throwaway hub (random free port, temp data dir) with Chrome via Playwright at 375x800, 768x800, 1440x800. One doc with sections: Table (12 cells of 40 chars, unbreakable), Pre (300 char single line in `<pre><code>`), Image (1200 px wide SVG), Plain. All sections opened. Screenshots in `review-ui-shots/` (table/pre/image/page at each width).

## Measurements (scrollWidth - clientWidth, px)
| Width | page | #columns | #columns parent | Table content block | Pre block | Image |
|---|---|---|---|---|---|---|
| 375 | 0 | 0 | 0 | 3080 (scrolls; card right 359 = row right 359) | 1580 in its own `pre` scroller | scaled to card (right 338 < 359) |
| 768 | 0 | 0 | 0 | 2687 (card right 752 = row right 752) | 1187 in `pre` | scaled (731) |
| 1440 | 0 | 0 | 0 | 2271 (card right 1424 = row right 1424) | 771 in `pre` | scaled (1403) |

- Scrolling the table block sideways (scrollLeft=500) leaves the page overflow at 0 and window scrollX at 0.
- Pre and image already stayed in the card before the change; the new `overflow-x-auto` does not change them.
- Principle View Utilization: holds. Cards fill the row at all three widths. No horizontal page scroll at 375.

## Findings (non-blocking)
1. At 375 px the table is cut at the card edge with no visible scrollbar (overlay scrollbars). The cut text is the only hint. Consider a later task for a scroll affordance.
2. Touch-target findings at 768 px: not measured; non-blocking by instruction (owner decision pending).
3. Pinned note ("Notatka wspolna") has no `.prose` block; wide content in the note was not tested.
