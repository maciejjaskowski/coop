# UI review 1: fit-tag-editor-popover-at-375 (commit c2a27e3)

Verdict: CHANGES REQUESTED

Method: two throwaway hubs (fix on 8431, `upgrade` baseline on 8432), temp data dirs, Playwright headless.
Widths 1440/1280/768/375, tags 0 / 3 / one very long tag (140 chars). Screenshots: `screenshots/review-ui-*.png`
(`review-ui-<fix|base>-<0|3|long>-<width>.png`).

## What works
- 375 px: popover is x 8..367 (viewport 375) for 0, 3 and long tags. No horizontal scroll. Not clipped. Baseline was clipped (0 tags: right edge 378).
- 768 / 1280 / 1440 with 0 and 3 tags: popover box identical to `upgrade` (224 px wide, same left/top). Desktop unchanged.
- Input accepts text; Save adds the tag; Cancel and outside click close the popover (375 and 768).

## Findings
1. (medium) Buttons are too small at 375 px. Save is 52x24, Cancel 41x24, input 341x26. Rule: touch targets >= 44 px at <= 768 px. The fix made the popover wide but did not make controls tall. Screenshot: `review-ui-fix-3-375.png`.
2. (medium) Esc does not close the popover (375 and 768; same on `upgrade`). Task asks "close by Esc/outside". Outside click works. Pre-existing, but the review checklist needs it. Either fix or file a follow-up.
3. (low) At 375 px the popover is `fixed` with `top:auto`, so it keeps its place on the screen when the page scrolls and leaves the +tag button (baseline popover moved with the page: 388 -> 238; fix stays at 388 while button moved 150 px). Screenshot: `review-ui-fix-scrolled-375.png`. Also a risk: a +tag button near the viewport bottom puts the popover below the visible area (not tested). Consider `absolute` with `left` computed from the section, or close the popover on scroll.
4. (low, pre-existing, not from this change) At 1440 with a very long tag, the +tag button sits at x ~1369 and the 224 px popover goes to x 1593: clipped at the right edge. Same on `upgrade`. Out of scope for the 375 task; suggest a follow-up (`right-0` when no room). Screenshot: `review-ui-fix-long-1440.png`, `review-ui-base-long-1440.png`.
5. (info) Focus ring: the input and buttons show the browser default focus outline; Tab from input goes to Save. Contrast was not changed by this commit. Not a blocker.

## Needed for APPROVED
Fix finding 1 (min 44 px height for input, Save, Cancel below 768 px, e.g. `max-md:min-h-11`). Findings 2 and 3: fix or file as follow-up tasks.
