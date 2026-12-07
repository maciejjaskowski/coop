# UI review 2: use-card-width-beside-prose-at-wide-screens (rework commit 78d8d77)

Verdict: **APPROVED** (no blocking findings; 3 non-blocking notes)

Method: throwaway hub (INTERACTIVE_DOCS_DATA under $TMPDIR, ephemeral port), real Chrome via Playwright, widths 375/768/1440/1536/1920/2560, languages en and pl. Docs seeded: long prose (heading, 8 paragraphs, 6-item list, pre block, 6 paragraphs, 120-char tag), short prose (2 paragraphs), 400-char unbroken string + 10 paragraphs, and a second doc turned into a 2-column board. Screenshots in `screenshots-ui2/` (`en-<w>-A-top|full.png`, `en-<w>-board-full.png`, `en-1920-focus.png`, `en-1920-scrolled-sticky.png`, `pl-375|1920-*`).

## Round 1 findings, re-checked
1. Unbroken string overlap (was BLOCKING): FIXED. At 1536/1920/2560 the 400-char string wraps to 4 lines inside column 1 (`en-1920-A-full.png`, "Unbroken"); paragraph overflow 0, sibling-block overlap 0 in all widths and both languages.
2. Short prose split (was medium): FIXED. "Short prose" is `auto` (one column) at every width, both paragraphs stacked left.
3. Wide gutter at 2560 (was low): FIXED. Column pair is capped (prose 1796 px wide, columns at x=293 and 1207); left aligned, constant gap. Empty right space at 2560 is the recorded known limit.

## Checks
- No page-level horizontal overflow at any width, en or pl (0 px everywhere).
- Columns: 2 only when the card is at least 1200 px (1536 card 1248 px: 2 columns; 1440 card 1152: 1; 1920, 2560: 2). 375/768/1440: 1.
- Board: at 1536, 1920 and 2560 with two board columns, every card (including long prose) stays one column (`en-1920-board-full.png`); at 2560 the board card is 1128 px, still one column.
- No paragraph or list item split across columns (`pSplit` 0, `splitLis` 0). Pre block and heading span both columns (`en-1920-A-full.png`).
- Reading line: 100ch cap holds (2560 column text ends about 880 px wide).
- Long tag: chip stays inside the card at all widths (right edge < card right). In the contents panel it wraps as a tall blob (existing behaviour, not this change).
- Sticky thread bar ("Wide A > Long prose" after scroll) and contents panel (sticky, current section highlighted, focus ring visible) intact: `en-1920-scrolled-sticky.png`. No CSS regression seen from the delete/restore.
- Focus visible: Tab shows `outline: auto 1px` on controls and the contents link (blue ring in `en-1920-scrolled-sticky.png`).
- Contrast: prose gray-700 on white about 10:1; +tag slate-600 (v88) passes. No colour changes in this commit.
- Touch targets: this commit changes no control sizes. Pre-existing small targets measured (not caused by this task): `+tag` 28x16, `edit` buttons 28x16 and 22x16, `+ Add a new section` 110x16, action buttons 24 px high at 375 px (44 px required at touch widths). Exactly-768 touch point: known, not re-raised.

## Non-blocking notes
1. After a spanning block (pre), column 2 starts about 12 px higher than column 1 (first-paragraph top margin; `en-1920-A-full.png`, "Q0" vs "Q3"). Cosmetic.
2. Column 1 can end with empty space when the column balance leaves a tall last paragraph (Unbroken at 1920/2560). Cosmetic, inherent to `break-inside: avoid`.
3. Reading order down column 1 then column 2 (documented limit); the 1200 px card threshold and the 1500-char threshold are by design.

Hub stopped (in-process server exited at script end); temp data is under $TMPDIR/ui2.
