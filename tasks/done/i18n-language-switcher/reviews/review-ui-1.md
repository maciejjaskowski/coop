# UI review, round 1: i18n-language-switcher (commit 9b07682)

Real Chromium at 375, 768, 1280, 1440. My screenshots: `screenshots/review-{375,768,1280,1440}-{en,pl}.png`. I viewed the implementer screenshots (`before-*`, `after-*`, `after-polish-*`). They use the short title "Switcher demo", which hides finding 1.

Measured:
- Touch target: 44 px high and at least 44 px wide at 375 and 768 (buttons 51 to 61 px wide); 24 px high at 1280 and 1440. OK.
- Contrast: active 6.29:1 (white on #4f46e5), inactive 7.58:1. OK.
- Focus: 2px outline visible by keyboard (test passes at 375 and 1440).
- Overflow: `scrollWidth` equals `innerWidth` at all widths. The bar does not scroll sideways. OK.
- Bar stays `position: sticky`, 56 px high. Switcher right edge is 16 px from the screen edge at 375.
- Pressed state is clear (filled indigo, bold, `aria-pressed`).

## Findings
1. (medium) At 375 px with a normal thread title, the switcher takes about 116 px and the title in the sticky bar shrinks to "A f..." (see `review-375-en.png` and `review-375-pl.png`, title "A fairly long thread title for review purposes"). Before the change the title was fully readable. This breaks the At first glance principle ("which thread am I looking at") at phone width. Fix options: move the switcher to its own row at 768 px and below, or let the `toc-select` shrink first. Add a UI test with a long title at 375 px that checks the title keeps a readable width.

Verdict: CHANGES REQUESTED
