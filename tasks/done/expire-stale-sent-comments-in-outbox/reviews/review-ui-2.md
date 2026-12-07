# UI review, round 2: expire-stale-sent-comments-in-outbox (rework ffefbc5)

Own run: temp copy of HEAD, real Chrome, seeded stale entry, own ephemeral hub, widths 375, 768, 1440.
Screenshots: `screenshots/review-ui-2-375.png`, `-768.png`, `-1440.png`; keyboard-focus crops `review-ui-2-focus-375.png`, `-768.png`, `-1440.png`.

## Measurements (getBoundingClientRect / getComputedStyle)
| Width | retry | discard | gap | overflow |
|---|---|---|---|---|
| 375 | 54.8 x 44 | 70.0 x 44 | 12 px | 0 |
| 768 | 54.8 x 24 | 70.0 x 24 | 12 px | 0 |
| 1440 | 54.8 x 24 | 70.0 x 24 | 12 px | 0 |

- Contrast (computed): text #991b1b (text-red-800) on white bubble, opacity 1. L = 0.0763, ratio = 1.05 / 0.1263 = 8.3:1 (needs 4.5:1). PASS for label and buttons.
- Focus: `:focus-visible` true, outline solid 2 px rgb(153,27,27), offset 2 px. Clearly visible in the focus crops. PASS.
- Layout: label on its own line, buttons on a row below with a 12 px gap; "yet" is not orphaned at 375. No horizontal overflow at 375, 768, 1440. PASS.
- Round-1 findings 2 (contrast, opacity), 3 (focus ring), 4 (orphan "yet"): FIXED. Finding 1 (touch target): FIXED at 375, NOT at 768 (below).

## Findings
1. (medium, Touch target principle) At exactly 768 px the buttons are 24 px high, not 44. `max-md:min-h-11` applies below 768 px (Tailwind `max-md` = `max-width: 767.98px`), but the principle and the task say touch widths are <= 768 px. The template already uses `@media (max-width: 768px)` elsewhere. Fix: use a breakpoint that includes 768 (for example `max-[768px]:min-h-11 max-[768px]:min-w-11`) and add 768 to the parametrized `test_stale_actions_are_large_enough_and_apart` (it covers only 375 and 1440, so it cannot see this).

Verdict: CHANGES REQUESTED
