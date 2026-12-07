# UI review, round 1: align-phone-breakpoint-js-with-tailwind-max-md (ca619d0)

Verdict: APPROVED

Real Chrome (playwright, channel chrome), en-US and pl-PL, list view and thread open, at 375, 767, 768, 1440.
Screenshots (I looked at each): `screenshots/pl-PL-375-list.png`, `screenshots/en-US-767-open.png`, `screenshots/en-US-768-open.png`, `screenshots/pl-PL-1440-open.png`.

## Measured results
| width | probe | list after thread click | toggle | horizontal overflow |
|---|---|---|---|---|
| 375 | block | collapsed (0) | 44 px | none (375/375) |
| 767 | block | collapsed (0) | 44 px | none |
| 768 | none | stays (384) | 16 px | none |
| 1440 | none | stays (384) | 16 px | none |
Same numbers in en and pl.

## Checks
- Boundary 767 vs 768: correct on both sides. The thread view at 767 takes the full width with a 44 px toggle strip; at 768 the list and the thread sit side by side.
- No flash on load: with a deep link, frame-by-frame pane width at 375/767 is 331/384 then 0 (the existing 150 ms collapse transition, same as before); at 768 it stays 384 with no change. The probe is read correctly at first paint.
- Resize across the boundary (1280 -> 767 -> 768 -> 767): the probe display and the toggle width follow the viewport at once (pure CSS). The list collapse state changes only on opening a thread, as before. Non-blocking, not a regression.
- a11y: probe has `aria-hidden="true"`, no text, 0x0 box. No noise.
- Touch target principle: toggle is 44 px wide at <= 767 px. The 768 px width has a 16 px toggle (desktop rule, 24 px target is the desktop minimum; this is the existing design and not changed here). Three `@media (max-width: 768px)` rules in `_template/doc.html` are the known deferred 768 issue, non-blocking.

## Non-blocking
1. At 768 px the toggle is 16 px wide, below the 24 px desktop target. Pre-existing, not part of this task.
