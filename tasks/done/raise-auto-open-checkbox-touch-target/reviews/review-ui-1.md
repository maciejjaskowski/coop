# UI review 1: raise-auto-open-checkbox-touch-target (commit ff40946)

Method: real Chrome via Playwright (channel chrome, sandbox off), throwaway hub on an ephemeral port with a temp data dir, one doc with one section. Screenshots: /private/tmp/claude-503/s/255347774213/scratchpad/shots/ (w375, w768, w1440, focus375).

## Measurements (label `#auto-open-on-reply-label`)
| Viewport | Label WxH | Page overflow | Result |
|---|---|---|---|
| 375 | 159.6 x 44 | none (scrollWidth 375 = clientWidth) | pass |
| 600 | 159.6 x 44 | none | pass |
| 767 | 159.6 x 44 | none | pass |
| 768 | 159.6 x 24 | none | desktop size kept (see finding 1) |
| 1280 | 159.6 x 24 | none | pass (>= 24) |
| 1440 | 159.6 x 24 | none | pass |

- Click toggles: at 375, clicks at the label text edge, bottom-left corner and bottom-right corner each toggled the checkbox.
- Focus: checkbox focusable, `:focus-visible` true, default 1px auto outline rgb(0,95,204); Space toggles it.
- Contrast: label text slate-600 rgb(71,85,105) on white = about 7.6:1 (>= 4.5).
- Toolbar layout: at 375 buttons wrap to 3 rows, label on its own row, 44 px high, no clipping; at 768/1280/1440 toolbar stays one row, sibling button heights unchanged (26 px). Layout not broken.

## Findings
1. NON-BLOCKING per orchestrator: at exactly 768 px the label is 24 px high (desktop size), while the Touch target principle says "<= 768 px" is touch width. Tailwind `max-md` stops at 767 px. Owner decision pending; other toolbar buttons behave the same (26 px at 768).

Template v84 vs v83: known, not a UI defect.

UI CHANGES REQUESTED (single point, finding 1, non-blocking per orchestrator)
