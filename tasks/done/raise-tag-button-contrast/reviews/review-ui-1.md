# UI review 1: raise-tag-button-contrast (commit 9ac4032)

Method: real Chrome (Playwright, channel chrome, sandbox off), throwaway hubs on ephemeral ports (not 8123/8161) with temp data dirs; one hub with sensitive mode on (default), one with `INTERACTIVE_DOCS_SENSITIVE=0`. Section "General" had two tags (alpha, beta), so chips and +tag both render. Colours are real computed values; ratio is WCAG relative luminance. Screenshots: `screenshots-ui/s<1|0>-<width>-<state>.png` (s1 = sensitive on, s0 = off; states rest, hover, focus, disabled, popover, plus `-button` crops). I looked at 1440 focus and 375 popover screenshots myself.

## +tag button text contrast (needs >= 4.5:1)

| Width | Rest | Hover | Focus | Disabled* | Sensitive on / off |
|---|---|---|---|---|---|
| 375 | 7.58 (rgb 71,85,105 on white) | 6.29 (indigo-600) | 7.58 | 7.58 | identical |
| 768 | 7.58 | 6.29 | 7.58 | 7.58 | identical |
| 1440 | 7.58 | 6.29 | 7.58 | 7.58 | identical |

*The +tag button has no disabled state in the product. I forced `disabled=true`: no style change (opacity 1, 7.58:1). Not a defect.

## Other checks

- Secondary look: PASS. Small `text-xs` text, no fill or border; the filled chips (slate-700 on slate-200) and the indigo Save stay visually stronger. It is now clearly darker than before and close in tone to the chip text, but the missing fill still marks it as a secondary control.
- Layout shift: PASS. Swapping the class to slate-400 and back gives identical button and header rects at all widths (only colour changed).
- Overflow: PASS. Horizontal scroll overflow is 0 px at 375, 768, 1440, with and without the popover open.
- Focus visible: PASS. `:focus-visible` is true after keyboard Tab; the browser default outline (auto, 1px, rgb 0,95,204) shows around the button (see `s1-1440-focus.png`). Outline contrast against white is above 3:1.
- Touch target at <= 768: 375 px = 44x44 PASS. At exactly 768 px the button is 27.7x16 (the max-md rule is below 768). Owner-pending, non-blocking, as agreed.
- Desktop (1440): 27.7x16 px, below the 24 px height of the Touch target principle's desktop minimum. This exists before the change, is out of scope for this task (separate touch-target task), noted only.
- Template version mismatch (v88): non-blocking, ignored.

## Notes: other tag controls (not blocking)

- Cancel link in the tag popover: slate-500 (100,116,139) on white = 4.76:1. Passes AA but with the smallest margin of the tag controls.
- Input placeholder "comma-separated tags…": gray-400 (156,163,175) on white = about 2.5:1. Fails AA for placeholder text. Suggest a follow-up task.
- Chips: 8.4:1, fine. Save: white on indigo-600 = 6.29:1, fine.

## Verdict

All blocking checks pass. The +tag text is 7.58:1 in rest, focus and disabled, 6.29:1 on hover, at all three widths, in both sensitive modes.

APPROVED

1. (Note, non-blocking) Tag popover placeholder is about 2.5:1; raise in a follow-up.
2. (Note, non-blocking) +tag is 27.7x16 px at exactly 768 px and on desktop; owner-pending and outside this task.
3. (Note, non-blocking) Cancel is 4.76:1, near the limit.
