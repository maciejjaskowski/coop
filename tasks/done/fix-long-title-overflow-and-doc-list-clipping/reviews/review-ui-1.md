# UI review 1: fix-long-title-overflow-and-doc-list-clipping (be14173)

Method: real Chrome via Playwright on a throwaway in-process hub on an ephemeral port (not 8123/8161), at 375, 768 and 1440 px. Doc page tested with 5 titles (120 unbroken W, long spaced, URL-like, Polish with diacritics, short). Screenshots are in review-ui-shots/ (list-*, list-open-*, doc-unbroken/spaced/url-*).

## Measurements
- `/`: scrollWidth equals innerWidth at 375, 768 and 1440, also with the left pane collapsed and re-expanded. Titles and slugs ellipsize and carry the full text in `title`.
- Doc page: scrollWidth equals innerWidth in all 15 combinations. At 375 the unbroken h1 wraps to 7 lines; switcher right edge 132, search 359. At 1440: h1 spans 272..879, switcher right edge 1284, search 1424. At 768: switcher 587, search 752.
- 768 and 1440: clicking a card opens the thread in the right pane (368 and 1040 px wide).

## Principles
- View Utilization: holds. A long title takes more lines, but the header stays inside the viewport. At 375 the left pane caps at 359 px; the right pane is 0 px (known, sibling task).
- At first glance: holds. A card shows a truncated title with the full text in a tooltip; the h1 shows the whole title.
- Other principles: not affected by this change; no regression seen.
- Touch target (measured; none introduced by this change): at 375 and 768 `Archive` is 42x16, `+ Add thread` 73x16, `+ Add group` 37x32 (768) and 33x48 (375), `New thread` 36 high, inputs 38 high, pane toggle 16 wide, short-title card link 42x42, long-title card link 42 high. The 768 px items are touch-target-only and non-blocking (owner decision pending).

## Findings (non-blocking)
1. 375 px on `/`: the right pane is 0 px wide; opening a thread shows nothing until the user taps the collapse toggle. Out of scope (sibling task).
2. Small touch targets listed above (Archive, + Add thread, + Add group, pane toggle, card link 42 px): propose a follow-up task.
3. 768 px: the "Interactive docs" heading and the "Sensitive information" badge crowd each other in the left pane header (list-open-768.png). Pre-existing.

VERDICT: APPROVED
