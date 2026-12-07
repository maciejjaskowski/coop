---
ui_principle: [View Utilization, Compression]
adr: []
findings: [A-01, B-09, C-09]
severity: high
---

# Contents panel must not cover the content

## Problem
The fixed 240 px Contents panel covers the left part of the content column at 1280 and 1440 wide. Section titles ("General", "Looks good"), the Add controls and the left side of the proposal diff are cut. The user cannot read or click what is under the panel. The panel also hides the connection status line.

## Evidence
- A-01: tasks/review_ui/screenshots/a-top-1280x720.png, tasks/review_ui/screenshots/a-top-1440x900.png, tasks/review_ui/screenshots/a-sharednote-1280x720.png
- B-09: tasks/review_ui/screenshots/b-thread-top-1440.png, tasks/review_ui/screenshots/b-thread-top-1280.png
- C-09 (status line part): tasks/review_ui/screenshots/c-offline-status-1440.png

## Acceptance criteria
- [ ] At 1024, 1280, 1440 and 1920 wide, no pixel of a section card, comment box, Add control or diff is covered by the Contents panel (check with bounding boxes: panel right edge <= content left edge).
- [ ] The panel has its own grid column, or a collapse toggle that gives its width back to the content.
- [ ] The status line ("disconnected - retrying...") is fully visible at every width.
- [ ] Panel state (open/collapsed) is remembered between visits.
- [ ] No horizontal scrollbar appears at any of the four widths.

## Test plan
- UI suite: Playwright loads a thread with 5 sections at the four widths and asserts no bounding-box overlap between the panel and each card, the Add box and the status line.
- Screenshot compare to the findings (before and after) at 1280 and 1440.
- No backend test.

## Notes
- Related: sticky-thread-header-and-toc-scroll-spy (it adds more fixed UI, so design both together) and wide-screen-utilization.
- PRD 4.2.15 describes the table of contents but not its layout; add one sentence on no-overlap to the PRD.
- The thread page is shown inside an iframe in the split-pane view (ADR 0045); check the widths for the iframe, not only for the window.

## Implementation
- `_template/doc.html`: the Contents panel is now a sticky `<aside id="toc-panel">` in its own flex column left of the thread column (no `fixed`). New `#toc-toggle` button next to `#status` hides or shows it; state is kept in `localStorage` key `coop.toc.collapsed`. The status line sits in the content column, so it is never covered.
- `agents/prd.md` (4.2.15, one sentence on no-overlap), `agents/ui-inventory.md`, `agents/TESTING.md` (new `tests/ui/` note).
- `tests/ui/test_contents_panel_layout.py`: Playwright test at 1024/1280/1440/1920 (panel right edge <= content left edge, no horizontal scroll, status visible) plus collapse persistence. Marked `ui` and deselected by default (`-m "not ui"` in pytest.ini) for the 0.1s budget; skips when Playwright or bundled Chromium is missing.
- No ADR change needed.
- Decisions: panel stays hidden below 1280 (existing xl rule; at 1024 nothing overlaps); toggle only shows at xl; content column keeps max-w-6xl and centres in the space right of the panel; localStorage key is global, not per doc. The iframe in the split-pane view uses the iframe width for the xl rule, so the panel hides when the pane is narrower than 1280.
- Iframe (ADR 0045): the xl rule follows the iframe width; covered by test_contents_panel_follows_iframe_width_adr_0045.
- Verified: measured bounding boxes before (overlap at 1280 and 1440; content left 88/168 vs panel right 256) and after (content left 280/280/520, no overlap, no horizontal scroll, collapse persists across reload). Screenshots in `tasks/review/contents-panel-overlap/` (before-*, after-*, *-collapsed-1440x900.png). `pytest -q`: 221 passed; `tests_ui`: 5 passed.
- Notes: the before and after 1024 screenshots are identical on purpose (the panel is hidden below xl). Changing the content padding from px-6 to px-2 is visually neutral below xl because the outer wrapper now adds px-4.
- localStorage read and write are handled in `readCollapsedPreference()` and `writeCollapsedPreference()` (console.warn on failure). Tests use bundled Chromium and skip when it is missing.

## Review

- Feature reviewer: approved.
- Code reviewer: approved.
- UI reviewer: approved.
- Merge commit: 1c5f87f.

### Follow-ups

- None.
