---
ui_principle: View Utilization
adr: []
findings: [A-02]
severity: low
---

# Use the empty card width beside prose at wide screens

## Problem
After `wide-screen-utilization`, section cards fill the width at 1920, but prose is capped at 100ch, so about 40% of each card body stays empty to the right of the text.

## Acceptance criteria
- [x] At 1920 wide, a section body shows useful content in the space right of the prose (for example the pinned shared note or a summary rail, or prose in two columns).
- [x] The reading line stays at most 100 characters.
- [x] The sticky-thread-header tests still pass.

## Implementation
- Template v98 (renumbered from v89 at merge): long section prose (at least `LONG_PROSE_MIN_TEXT_CHARS` of text, class `section-prose-long`) is laid out in two CSS columns when its card is at least 1200 px wide (container query on the `section-card` container, not the viewport). Short prose and narrow cards (for example a two-column board at 1920) stay in one column.
- Each column is at most `--reading-line-max` (100ch); the column pair is capped at two columns plus gap and left aligned, so the gap stays constant. At 2560 px the card keeps empty space to the right of the capped pair (known, by design: the reading line stays at most 100 characters).
- Unbroken strings wrap inside their column (`overflow-wrap: anywhere`); paragraphs, lists, quotes and code do not split across columns (`break-inside: avoid`); tables, pre, iframes, divs, svg, figure, img and headings span both columns.
- Choice: two prose columns, not a pinned-note rail.
- Tests: `tests/ui/test_use_card_width_beside_prose.py` (12): two columns and reading line at 1536/1920/2560, fill of the card at 1920, 400-character unbroken string stays in its column, short prose one column, narrow board card one column, one column at 375/768/1440. Red-first: run against the previous commit's template, the 5 new-behaviour tests failed (unbroken string x3, short prose, board).
- Also run: wide-screen-utilization 19, sticky thread header 42 (one load flake, green alone), contents panel 6, collapse controls 35, long tag containment 6, backend 403.
- Screenshots: `tasks/review/use-card-width-beside-prose-at-wide-screens/screenshots/rework-*.png`.
- Limits: reading order runs down column 1 then column 2; diagrams split the columns into bands; a card narrower than 1200 px never gets columns.

## Review
- Round 1 (57cfef9): feature, code and UI asked for changes (unbroken string overlap blocking, short prose split, 2560 gutter, multi-column board, magic constants in tests).
- Round 2 (78d8d77): feature, code and UI APPROVED. Non-blocking: no test covers the `break-inside: avoid` rules; column two offset after a spanning pre block.
- Merged at template v98 (renumbered from v89). Reports in `tasks/done/use-card-width-beside-prose-at-wide-screens/reviews/`.
