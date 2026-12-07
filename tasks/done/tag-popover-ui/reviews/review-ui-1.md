# UI review 1: tag-popover-ui

Verdict: APPROVED (non-blocking findings below)

Branch task/tag-popover-ui (9b7aebc, 41d8671, 1a4b637, 3f10826). Real Chromium via Playwright, throwaway hub on a free port. Screenshots: `screenshots-ui1/`; raw measurements: `screenshots-ui1/results.json`.

## Tests run (one file at a time)
phone_position 4 passed; clear_of_neighbour 7; toggle_link 2; popover_fit 7; dismiss 7; touch_target 4; contrast 36 passed (about 94 s).

## Verified in the browser (en and pl, 375/768/1280/1440, 17 sections)
- 375: popover is 4.0 px under its button (measured), 8 px viewport margin, never overlaps the button. It goes above the button when there is no room below (button at y=623 gives popover 505..619). It follows window scroll (scroll 60 px gives popover -60 px) and resize. At heights of 240 px and more it is not under the sticky thread bar (56 px) when the button is just below the bar.
- 768/1280/1440: one row (input, Save, Cancel), 384 x 44 px, centred beside the button, to the right. It opens to the left when the right side lacks room (long title at 768: right edge 605.9, inside the viewport). It never covers the next +tag button (collapsed rows 58 px apart): no overlap, and the next button is the element at its own centre (`elementFromPoint`). A click on the neighbour works.
- Keyboard: Enter on +tag opens; Tab order is input, Save, Cancel; Escape closes and focuses the +tag button (all sections, all widths). Focus ring visible (outline auto, 1 px) on all four controls.
- No horizontal overflow at any width or language. pl labels fit (Save 63 px).
- Touch targets at 375: +tag 44x44, input 44 high, Save 52-63 x 44, Cancel 44x44.
- Contrast: the automated test covers rest, hover and focus at 375 and 1440 and passes. Cancel (slate-500) is 4.76:1 by hand.

## Findings
1. (low, non-blocking) The popover is not clamped under the sticky thread bar at very short viewports. At 375x200 with the +tag button at y=64 (just under the 56 px bar) there is no room below, so the popover goes above and is clamped to y=8. It spans 8..122, sits under the sticky bar and covers its own button (`elementFromPoint` at its top-left is not the popover). At 375x240 it is fine. This is the task's own open question; it needs a very short viewport (for example a soft keyboard on a small phone). Fix idea: use the bottom of the sticky bar as the minimum top, and use the side with more room. Screenshot: `screenshots-ui1/edge-tiny-375-y60.png` (taken at 375x240, the passing case; the 375x200 case is from measurement).
2. (low, non-blocking) At exactly 768 px the layout is the desktop one (md breakpoint): +tag is 27.7 x 16 px, input 26 px, Save/Cancel 24 px high. The Touch target principle says 44 px at <= 768; the tests treat 767 as the last phone width. Pre-existing, not caused by this change.
3. (nit) On desktop the +tag button is 27.7 x 16 px (height under 24). Pre-existing; the row spacing keeps taps safe.
4. (nit) The contrast test takes about 94 s for one file (36 cases); consider fewer parametrisations.
5. (nit) The author's stated limit holds: if neither side has room the popover can overlap its button. Not reachable at 768 and up with realistic titles.
