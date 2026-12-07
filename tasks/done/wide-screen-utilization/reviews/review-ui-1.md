# UI review 1: wide-screen-utilization (commit 901701f)

Method: Playwright Chromium against a throwaway hub, doc with 3 long-prose sections (+ table, code block), widths 375, 768, 1024, 1440, 1920, one column and then 3 columns (clicked "+ Column left" and "+ Column right"). Principles: View Utilization (main), Touch target. Throwaway measurement file deleted, not committed.
Screenshots: `screenshots/ui1-{375,768,1024,1440,1920}-{one,three}-col.png` (reviewer's own; the implementer's are `after-*.png`).

## Measurements (CSS px)
| width | scrollWidth | contents panel | columns box (x, w) | right gutter | used width | prose p width |
|---|---|---|---|---|---|---|
| 375 | 375 | hidden | 16, 343 | 16 | 91% | 301 |
| 768 | 768 | hidden | 16, 736 | 16 | 96% | 694 |
| 1024 | 1024 | hidden | 16, 992 | 16 | 97% | 881.8 |
| 1440 | 1440 | 16..256 | 272, 1152 | 16 | 98% | 881.8 (100ch) |
| 1920 | 1920 | 16..256 | 272, 1632 | 16 | 98% | 881.8 (100ch) |

No horizontal page scroll at any width, with one or three columns. With 3 columns: 1440 and 1920 fit without scrolling (373 px and 533 px each); 1024, 768, 375 scroll inside the columns container only (colsScroll 96/352/718), as ADR 0023 intends.

## View Utilization
PASS. The dashed gutters are gone, outer gutters are 16 px everywhere, the 1920 right-hand empty band is gone. Cards are full width. Observation (already filed as `use-card-width-beside-prose-at-wide-screens`): at 1920 the prose in a one-column card stops at ~880 px and the right ~40% of the card body is empty (see ui1-1920-one-col.png). Not a defect of this task.

## Touch target: moved "+ Column left / + Column right" buttons
| width | left button | right button | spacing to neighbour |
|---|---|---|---|
| 375 | 94.1 x 26 | 101.8 x 26 | 8 px |
| 768 | 94.1 x 26 | 101.8 x 26 | 8 px |
| 1024+ | 94.1 x 26 | 101.8 x 26 | 8 px |

- Desktop (>= 24 px): PASS.
- Touch widths (<= 768, need 44 x 44 or enough spacing): 26 px high, below 44. Before the change the buttons were 24 px wide full-height strips, so this is not a regression and the area is larger, but the principle is still not met. The same 26 px height applies to the neighbours "Collapse all", "Expand all", "Hide outdated" in the same toolbar; the fix belongs to the whole toolbar.

## Findings
1. (low, non-blocking) Toolbar buttons incl. "+ Column left/right" are 26 px high at 375 and 768 (need 44). Suggest a task `raise-toolbar-button-touch-targets` (min-h 44 px at <= 768 via a media query). Not required for this task because the toolbar-wide fix would also change unrelated buttons.
2. (info) At 375 the toolbar wraps into three rows and pushes the first card to y=309 of 700; acceptable but it costs vertical space on phones. Part of finding 1 task.

Verdict: APPROVED
