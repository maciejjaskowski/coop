---
ui_principle: View Utilization
adr: []
findings: [A-02]
severity: medium
---

# Use the full width on wide and narrow screens

## Problem
At 1920 wide the reading column is about 1100 px and about 400 px on the right stays empty. At 1024 wide two empty dashed gutters take about 100 px. Screen space is wasted on both ends, so the user sees less content than the screen allows.

## Evidence
- A-02: tasks/review_ui/screenshots/a-top-1920x1080.png, tasks/review_ui/screenshots/a-top-1024x700.png

## Acceptance criteria
- [ ] At 1920 wide, at least 90% of the width is used by content, panels or the pinned note (for example a second column for the shared note or summary).
- [ ] At 1024 wide, no empty gutter wider than 16 px on each side.
- [ ] The reading line stays at most about 100 characters long for text blocks.
- [ ] No horizontal scrollbar at 1024, 1280, 1440 and 1920.

## Test plan
- UI suite: Playwright measures the content bounding box at four widths and asserts the used-width ratio and the gutter size.
- Screenshot before/after at 1024 and 1920.

## Notes
- Do this after contents-panel-overlap and pin-shared-note-and-clearer-proposal-diff: the pinned note can fill the wide right side.
- Interacts with the user-defined columns layout (ADR 0023); check that wide columns still work.

## Implementation
What changed (`_template/doc.html`, template v69 (was v66 on the branch, renumbered at merge); `agents/ui-inventory.md` updated; no ADR, none needed):
- Removed the `max-w-6xl mx-auto` cap and the inner `px-2`: the doc body fills the width beside the contents panel; outer gutters are 16 px at every width (375 to 1920).
- Moved `#add-column-left` / `#add-column-right` (same ids, same handlers) from two dashed side gutters (~32 px each) into the new-section toolbar, labelled "+ Column left/right" (min 24 px high). ADR 0023 columns still work (test adds a column).
- Reading line: `.prose > :is(p, ul, ol, blockquote, h1-h4)` capped at `--reading-line-max: 100ch`. Tables, code and diagrams stay full width.

Tests: new `tests/ui/test_wide_screen_utilization.py` (19 tests: used width >= 90% at 1024/1280/1440/1920, gutters <= 16 px and no horizontal scroll at 375/768/1024/1280/1440/1920, add-column buttons outside the side gutters and >= 24 px, 100ch line cap, add column still works). 9 of 19 fail on the old template, all pass now. Also passing: full sticky-thread-header file (42; one CDN `Page.goto` timeout passed on retry), `test_contents_panel_layout.py` (6).
Screenshots (`screenshots/after-{1920,1440,1024,768,375}.png`) were viewed.

Known limitation: with one column at 1920 the section cards fill the width, but the prose inside stays 100ch wide, so the right part of each card body is empty. Follow-up `use-card-width-beside-prose-at-wide-screens` files this.

## Review
Round 1: feature reviewer APPROVED, code reviewer APPROVED, UI reviewer APPROVED. Reports in `tasks/done/wide-screen-utilization/reviews/`; screenshots in `tasks/done/wide-screen-utilization/screenshots/`.
- Template version: v69 (renumbered at merge; the branch had v66, upgrade was at v68).
Non-blocking notes:
- Tests hardcode the 24 px minimum and the 100ch reading line instead of reading them from the template.
- Toolbar buttons (+ Column left/right, Collapse all, Expand all, Hide outdated) are 26 px high; 44 px is the phone minimum. Follow-up: `raise-toolbar-button-touch-targets`.
