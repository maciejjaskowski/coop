# UI review 2: fit-tag-editor-popover-at-375 (rework commit c4f8ccd)

Verdict: APPROVED

Method: two throwaway hubs (fix on 8441, `upgrade` baseline on 8442), temp data dirs, Playwright (Chrome). Tags 0 / 3 / one 140-char tag.
Widths 375 / 768 / 1280 / 1440. Screenshots: `screenshots/review-ui-2-<fix|base>-<0|3|long>-<width>.png`.

## Measured (fix, 375 px)
| Tags | Popover x | Input | Save | Cancel | Scroll X |
|---|---|---|---|---|---|
| 0 | 8..367 | 341x44 | 52.3x44 | 44x44 | none |
| 3 | 8..367 | 341x44 | 52.3x44 | 44x44 | none |
| long | 8..367 | 341x44 | 52.3x44 | 44x44 | none |

Viewport is 375 wide, so the popover is fully inside. Input, Save and Cancel are all >= 44 px high. Cancel is 44 wide. Save is 52.3 wide (>= 44).

## Desktop check
At 1280 and 1440 (0, 3, long tags) the popover, input, Save and Cancel boxes are identical to `upgrade` (popover 224x76, input 206x26, Save 52.3x24, Cancel 41.3x24).

## Findings
1. (info, owner decision) 768 px: input 206x26, Save 52.3x24, Cancel 41.3x24, popover 224 wide. Same as `upgrade`. `max-md` is < 768, rule says <= 768. Open owner decision, not a blocker.
2. (info) Esc does not close the popover at 375 and 768. Same on `upgrade`. Not in the task criteria.
3. (info, pre-existing) Click outside did not close the popover in this round (tried 3 points at 375 and 768), on both fix and `upgrade`. Round 1 said it closed. Cancel and the +tag toggle do close it. Same behaviour on `upgrade`, so not from this change. Suggest a follow-up task.
4. (info, pre-existing) After Save, the editor stays open (chip is added). Same on `upgrade`.
5. (info, carried from round 1, not re-measured) At 375 the popover is `fixed top-auto`, so it stays on screen when the page scrolls. Classes are unchanged in c4f8ccd. Follow-up, not a blocker.
6. (info, pre-existing) 1440 with a very long tag: popover can clip at the right edge, same as `upgrade`.

## Result
Round 1 finding 1 (touch targets) is fixed. All task criteria (fit at 375, desktop unchanged) are met. No blocking findings.
