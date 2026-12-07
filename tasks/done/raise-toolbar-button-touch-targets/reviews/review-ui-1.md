# UI review 1: raise-toolbar-button-touch-targets (commit e0715c8)

Verdict: **APPROVED**

Method: throwaway hub on a free port, temp INTERACTIVE_DOCS_DATA, Playwright with Chrome. Real `getBoundingClientRect` boxes, compared with the `upgrade` branch (same doc, same viewport).

## Box sizes (width x height, px)
| Button | 1440 | 1280 | 768 | 767 | 375 |
|---|---|---|---|---|---|
| + Column left | 94x26 | 94x26 | 94x26 | 94x44 | 94x44 |
| + Column right | 102x26 | 102x26 | 102x26 | 102x44 | 102x44 |
| Collapse all | 83x26 | 83x26 | 83x26 | 83x44 | 83x44 |
| Expand all | 76x26 | 76x26 | 76x26 | 76x44 | 76x44 |
| Hide outdated | 98x26 | 98x26 | 98x26 | 98x44 | 98x44 |

- At 1440, 1280 and 768 every x, y, width, height is identical to `upgrade`. Desktop is unchanged.
- At 767 and 375 all five are >= 44x44.
- Toolbar panel height: 375 = 162 px (was 126), 767 = 78 px (was 60). Expected: row height grew, and at 375 the buttons wrap to two rows (3 + 2).

## Checks
- No horizontal overflow: scrollWidth == clientWidth at 1440, 1280, 768, 767, 375.
- Wrap at 375: clean, two rows, gaps stay 8 px, nothing clipped (`screenshots/review-375-toolbar.png`, `review-375-page.png`).
- Contrast: text `rgb(71,85,105)` on white, about 7.6:1 (>= 4.5:1). Unchanged.
- Focus visible: `Collapse all` shows a 1 px auto outline when focused (`screenshots/review-375-focus.png`).

## Findings
1. (info, not blocking) The "Auto-open on new reply" checkbox is 16x16 px at 375. The task covers only the five buttons, so this is out of scope. Suggest a follow-up task if wanted.
2. (info) The dev's own `after-*` screenshots match what I measured. I did not change them.

Screenshots (mine): `screenshots/review-375-toolbar.png`, `review-375-page.png`, `review-375-focus.png`, `review-768-toolbar.png`, `review-1440-page.png`. Untracked.
