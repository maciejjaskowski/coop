# UI review 3: change-markers-and-reply-evidence (HEAD 65db335)

Verdict: APPROVED (no findings)

Method: real Chrome (Playwright channel chrome), throwaway hub on port 8173 with a temp data dir, hubs 8123/8161 untouched. Screenshots in `review-ui-screenshots-3/`. Tests run once each with `-m ui`: test_0055_change_markers_and_reply_evidence.py 27 passed; test_contents_panel_layout.py 6 passed.

## Round 2 finding 1 (clipped "Close changes" at 375): FIXED
Computed `min-width` on the column is now `min(352px, 100%)`. At 375 the section column is 263 px = the `.columns > div.overflow-x-auto` width (263), so nothing sits past the clip edge. Right edges versus the clip ancestor right edge (319 px) at 375: "Close changes" 285, "Send" 298, "Edit" link 100, evidence URL 290. All inside (`diff-375.png`, `diff-el-375.png`: "Close changes" fully readable). At 768 (clip 712) and 1440 (clip 1384) all controls also inside. Document overflow (scrollWidth - innerWidth) = 0 at every width.

## No regression
- Floor still honoured: 3 columns at 768/1280/1440 are each 352 px (22rem); the row scrolls horizontally (scrollWidth 1088 vs 656/912/1072 visible) and `scrollLeft` moves (`cols3-768.png`, `cols3-1280.png`, `cols3-1440.png`). 2 columns: 352+352 at 768 (row scrolls, 720 > 656), 448x2 at 1280, 528x2 at 1440 (fill the row). 1 column fills the row at all widths. At 375, 2 and 3 columns are 263 each and the row scrolls (558 of 821).
- Resize 1440 -> 768 -> 375 -> 1280 -> 1440 in one page: column widths follow (1072, 656, 263, 912, 1072), no document overflow.
- Column collapse (32 px strip, min-width reset to auto) and expand restore the floor; N/M/W width toggle gives `min(256px|352px|544px, 100%)`, correct.
- Draft text typed in a comment box survives a reload.
- Sticky thread bar: 56 px at top 0 at 375 and 1440. Contents panel at 1440 intact (`cols1-1440.png`, `toc-1440.png`). Pinned note present and not overlapped.
- Console: only one 404 resource (same as round 2, not from this change); no other errors.

## Notes (not findings)
- At 768 with 3 columns the third column is cut by the row's horizontal scroll by design (scroll row), not a clip bug.
- `toc-1440.png` shows a doubled thread bar at the bottom; it is a Playwright screenshot artifact after a viewport resize, the fresh-page `cols1-1440.png` is clean.
