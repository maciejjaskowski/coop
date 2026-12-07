# UI review 2: change-markers-and-reply-evidence (HEAD 27e7ce9)

Verdict: CHANGES REQUESTED (1 minor finding; round 1 findings 1, 2, 4, 5 are fixed, finding 3 is only partly fixed)

Method: real Chrome (Playwright), throwaway hub on port 8172 with a temp data dir, widths 1440/768/375, hubs 8123 and 8161 untouched. Screenshots in `review-ui-screenshots-2/`. UI test file run once with `-m ui`: 26 passed.

## Round 1 findings
1. Contents marker below xl: FIXED. `#toc-select` options at 768 and 375: `... 'Plan (updated)', 'Other'`; unchanged sections have no suffix.
2. Word diff paragraph boundaries: FIXED. Diff reads "alpha BETA9 BETA1540 gamma keep this paragraph9 paragraph1540" (`diff-header-375.png`, `pinned-diff-1440.png`): words stay apart, del and ins separate.
3. "Close changes" clipped at 375: NOT FIXED, see finding 1 below. The implementer's test only checks the button is inside the 375 px viewport; the clipping comes from an inner scroll container, so the test cannot see it.
4. Inert evidence contrast: FIXED. `.evidence-inert` colour rgb(71,85,105) = #475569 on rgb(238,242,255): about 6.9:1 (>= 4.5).
5. ToC chip 11px: ACCEPTABLE. Computed 11px, 57x20 px chip, "updated" text #92400e on #fef3c7 (6.4:1), fits the contents row at 1440 (chip right 208, row right 239; `toc-chip-1440.png`). It is a passive label in the list; the action target is the 24 px title-bar marker. Keep.

## Findings
1. Diff header "Close changes" still visually clipped at 375 (minor). Layout at 375: diff box x 77-387, article 56-408, viewport 375. Cause: the `.columns` wrapper (`flex-1 min-w-0 overflow-x-auto`, older shell code) is only 263 px wide and ends at x 319, while the section column inside is 352 px wide. The diff box therefore ends 68 px past the clip edge. The button sits at x 275-374 (99 px wide) and only 275-319 is visible: the screen shows "Close" and a cut "changes" (`diff-header-375.png`). The wrap fix does not help, because the header wraps against the 310 px diff box, not the 263 px visible area. The same clip cuts "Send" to "Se", the "edit" links and the evidence URL (`diff-375.png`).
   Reachability: no control is unreachable. The wrapper scrolls horizontally (scrollWidth 1304), the visible 44 px of the button can be clicked (Playwright click closed the diff), and keyboard focus scrolls it into view. Nothing overflows the document (scrollWidth - innerWidth = 0 at all widths). So it is a visual defect, not a blocker.
   Fix (any one): give the section column `max-width: 100%` / `min-width: 0` inside `.columns` at narrow widths so it is 263 px, or let the diff header buttons use `flex-shrink` with a shorter label ("Close") below sm. Add a test that compares the button right edge with the `.overflow-x-auto` ancestor right edge, not with the viewport.

## Checked and fine
- Marker, diff, evidence at 1440/768/375: no horizontal document overflow; marker inside viewport; evidence links wrap; `javascript:` quote text inert, section-id link underlined; console shows only the Tailwind CDN warning and one 404 not from this change.
- Pinned note interaction (not covered in round 1): the pinned bar sticks at y 68-108 below the 56 px thread bar at 1440 and 375. Clicking a marker scrolls the diff to y 556 / 618, well below the stack (`pinned-diff-1440.png`, `pinned-diff-375.png`). Expanding the pinned note keeps the diff open and does not move or hide it; the note overlays content as designed (`pinned-expanded-375.png`). Marker and "Close changes" are not covered by the pinned bar.
- Matching contents chip: the task file has no separate "matching contents chip" requirement. The acceptance criterion is "The contents list shows the same marker for changed sections" (3rd box). That is met at xl+ by `.toc-change-marker` ("updated" chip) and below xl by " (updated)" in `#toc-select`. The phrase in the brief is most likely that criterion (round 1 used the term for "no history on identical rewrite", also fine).
- Other acceptance criteria seen working: badge "updated Xm ago" in the title bar; one click shows the diff vs previous version; evidence optional, absent means no block; section evidence opens in-app. SKILL.md criterion is for the code reviewer.
