# UI review, round 2: show-failed-save-message-for-resolve-toggle

Commit 06b705d against `agents/REVIEW_UI.md`. Playwright chromium, 12 sections, failing PUT, Resolve on section 10 after scroll. Screenshots: `screenshots/review-failed-toast-375-2.png`, `-768-2.png`, `-1440-2.png`.

| Check | 375 | 768 | 1440 |
|---|---|---|---|
| Toast in viewport (top..bottom, vh 800) | 726..784 | 746..784 | 746..784 |
| position / pointer-events | fixed / none | same | same |
| Size | 343x58 (2 lines) | 362x38 | 362x38 |
| Font | 14px, weight 600 | same | same |
| Colour | #991b1b on #fef2f2 | same | same |
| Contrast (computed) | 7.60:1, passes AA | | |
| role / text source | status / textContent | | |
| Overlap with clicked Resolve button | none | none | none |
| elementFromPoint at Resolve button centre | the button | the button | the button |
| Page height before / after failure | 3935 / 3935 | 3389 / 3389 | 3145 / 3145 |
| Thread bar (y 0..56) | not covered | not covered | not covered |
| Cleared after next successful click | yes, hidden | yes | yes |

## Findings
1. (resolved) Round 1 blocker: message now visible wherever the section is, with no layout shift (page scroll height unchanged; test `does_not_move_the_page` passes). Round 1 findings 2 (shift) and 3 (12 px low emphasis; now 14 px semibold on tinted box with border) fixed.
2. (note) At 375 the toast (58 px) covers the lowest part of the viewport. It hides the lower part of the content under it (in the screenshot, the lines under Section 10's header) but never the thread bar and never the clicked Resolve button; it has `pointer-events-none`, so taps pass through to any Send button below it. A Send button hidden under the toast stays tappable but not visible while the toast is shown. Acceptable; the toast stays until the next Resolve click, so a user may scroll with it covering a strip of content. Consider an auto-dismiss or a close control in a later task. Not blocking.
3. (note) Round 1 finding 4 (focus after poll re-render goes to body) is old behaviour of `render()`; out of scope.

UI file: 20 passed.

Verdict: APPROVED
