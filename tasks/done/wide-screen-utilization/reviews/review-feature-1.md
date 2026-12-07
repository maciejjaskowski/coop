# Feature review 1: wide-screen-utilization (commit 901701f)

Compared with task file `tasks/review/wide-screen-utilization.md` (finding A-02, View Utilization). Reviewer measured in real Chromium (see review-ui-1.md for numbers).

## Acceptance criteria
1. 1920 wide, >= 90% used: PASS. Contents panel left edge 16 px, columns right edge 1904 px = 98% of 1920 (also 98% at 1440, 99% at 1024).
2. 1024 wide, no gutter > 16 px per side: PASS. Left 16 px, right 16 px (columns x=16, width 992). Dashed side gutters are gone.
3. Reading line <= about 100 characters: PASS. Prose paragraph is 881.8 px wide at 1440 and 1920 (= 100ch). Tables, code stay full width by design.
4. No horizontal scrollbar at 1024/1280/1440/1920: PASS. documentElement scrollWidth == clientWidth at 375, 768, 1024, 1440, 1920 (also with 3 columns). Wide columns scroll inside the columns container only.

## Other checks
- ADR 0023 columns: `#add-column-left/right` keep ids and handlers. Adding left and right columns gives 3 columns at all widths. At 1440/1920 three columns fit without scroll; at 375/768/1024 they scroll inside `#columns` parent, page does not. PASS.
- Earlier tasks: contents-panel-overlap test file (6) passes; sticky header layout not disturbed (toc 240 px at 1440/1920, columns start at x=272, no overlap).
- Tests: backend 321 passed, 1 skipped. `test_wide_screen_utilization.py` 19 passed (92 s). `test_contents_panel_layout.py` 6 passed.
- Docs: `agents/ui-inventory.md` updated in the two places that mention the buttons and the width cap. Template v66 note in header is present.
- Known limitation (prose leaves about 40% of a card empty at 1920) is honest and filed as `use-card-width-beside-prose-at-wide-screens` (todo, in prioritized.csv). This is acceptable: the task criterion measures width used by content/panels, and cards count.

## Findings
None blocking.

Verdict: APPROVED
