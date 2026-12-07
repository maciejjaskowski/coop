# UI review 1: use-card-width-beside-prose-at-wide-screens (commit 57cfef9)

Verdict: **CHANGES REQUESTED**

Method: throwaway hub on an ephemeral port (sandbox off for port binding), Playwright Chromium, seeded doc with long prose (headings, list, code, table, image), short prose, unbroken strings, and a collapsed card. Widths 375, 768, 1440, 1536, 1920, 2560. Screenshots in `screenshots/` (`<w>-top.png`, `<w>-full.png`, `1920-*.png`).

## Findings

1. **BLOCKING - long unbroken string overlaps column 2 (1536+).** A 400-char word or long URL in a paragraph in column 1 is not wrapped; the `<p>` is 779 px wide but scrollWidth is 3713 px, so the text paints over the paragraph in column 2 and becomes unreadable (`screenshots/1920-full.png`, section "Unbroken"; measured: col-1 p `[293..1072]`, scrollWidth 3713). Before the change the same string ran off to the right with nothing under it (also overflows the card at 1440 and below; existing, not a regression), but now it damages other content. Fix: `overflow-wrap: anywhere` (or `break-word` + `min-width:0`) on `.section-prose` children, at least in the 2-column mode. Page-level `scrollWidth` shows no horizontal overflow at any width (0 px), because the overflow is inside the card.
2. **Medium - short prose is split across two columns.** A card with two short paragraphs puts one paragraph in column 1 and the other far right in column 2, with a 800 px gap (`1920-full.png`, "Short prose"). The task note says short cards fill column 1 only; the measured result does not match (browser balances columns). Reading short text becomes a left-right jump. Suggest `column-fill: auto` with a max column height, or enable columns only when the prose is long (for example a `min-height`/line-count threshold or JS class), or `orphans/widows` plus a minimum column height.
3. **Low - wide gutter between columns at 2560.** Each column is about 1100 px wide but text is capped at 100ch (about 880 px), so the visible gap between text blocks is about 250 px at 2560 (`2560-top.png`) versus 32 px at 1536. Not wrong (the 100ch cap holds), but the gutter looks uneven. Optional: centre or cap the column count box to `2 * 100ch + gap`.
4. **Low - reading order and two-pass scroll (known limit).** Text runs down column 1 then column 2; in a 14-paragraph section the reader scrolls past column 1 (about 900 px at 1920), then back up for column 2. Documented in the task. Accepted, but see finding 2.
5. **Note, not blocking - touch target at exactly 768 px.** Deferred by owner; the toolbar buttons at 375 look at least 38 px tall (`375-top.png`); not measured further.

## Checks that pass

- Breakpoint: 1535 px = 1 column (`auto`), 1536 px = 2 columns. 375, 768, 1440 = 1 column.
- Reading line: each column keeps the 100ch cap (text ends about 880 px wide at 2560, 1197 px max measured for headings in the 1590 px wide card).
- Spanning: table, `pre`, image and `h3/h4` span both columns (`1920-full.png`). Headings are never at a column bottom because they span (no orphan headings seen). List items do not split across columns (0 of 8 `li` had rects in two columns; list divides 4/4).
- Code block not split; image not split; table not split.
- Collapsed card: collapses to a compact row; expand gives 2 columns again (lefts 293 and 1104).
- Text selection across columns: a range from paragraph 6 (col 1) into paragraph 9 (col 2) selects 1407 chars in DOM order, with highlight rects in both columns (`1920-selection.png`).
- Comments: comments are per section (textarea under the card, full width); typing works; no anchor to prose positions exists, so columns do not affect it.
- Search: the result click highlights the section card (`.search-hit` outline on the `article`), which is unaffected by columns (`1920-search-hit.png`).
- Sticky header: TOC jump to "Unbroken" puts the card top at 442 px under a 56 px bar (not covered); `scroll-padding-top` unchanged.
- Contrast: prose `rgb(55,65,81)` on white, about 10:1.
- Focus visible: Tab to a button in the card shows `outline: auto 1px rgb(0,95,204)` (`1920-focus.png`), bar does not cover it (top 897 vs bar bottom 56).
- No page-level horizontal overflow at 375, 768, 1440, 1536, 1920, 2560.
