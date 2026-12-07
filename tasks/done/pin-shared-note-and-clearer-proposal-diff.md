---
ui_principle: [Compression, No surprises]
adr: [0036, 0041, 0043]
findings: [B-01, A-08]
severity: medium
---

# Pin the shared note and show the proposal diff clearly

## Problem
The shared note is the current shared understanding with the agent, but it is a normal section in the middle of the page and scrolls out of view. When the agent proposes a new note, the red/green diff sits in a 250 px scroll box, and at 1280 its left part is hidden. The user cannot see easily what changes from what to what.

## Evidence
- B-01: tasks/review_ui/screenshots/b-thread-full-1440.png, tasks/review_ui/screenshots/b-scrolled-bottom-1440.png
- A-08: tasks/review_ui/screenshots/a-sharednote-1280x720.png, tasks/review_ui/screenshots/a-sharednote-1920x1080.png

## Acceptance criteria
- [ ] The shared note (or a one-line collapsed version of it) is visible at every scroll position, in the sticky header or the side panel.
- [ ] One click expands the pinned note to full text.
- [ ] A pending proposal (ADR 0041) is marked in the pinned note, so the user sees it without scrolling.
- [ ] The diff box shows all changes without an inner scroll up to 60% of viewport height; beyond that it scrolls.
- [ ] The diff highlights changes at word level, not only whole lines.
- [ ] No part of the diff is hidden by another panel at 1280 wide.
- [ ] "Keep", "edit" and "ignore" stay as today (PUT /api/shared-note is the only accept path, ADR 0041).

## Test plan
- Backend (ADR 0041 tests): no change expected; keep the existing proposal sidecar tests green.
- UI suite: Playwright scrolls to the bottom and asserts the pinned note is visible; creates a proposal and asserts the diff box height shows all changed lines and word-level marks exist.

## Notes
- Depends on layout from sticky-thread-header-and-toc-scroll-spy and contents-panel-overlap.
- ADR 0036 says the agent is never notified when the note changes; pinning only changes display, so no ADR change is needed.

## Implementation
- Template version 55 -> 56 (`_template/doc.html`). No ADR needed: display only (ADR 0036, 0041 unchanged).
- `#pinned-note`: sticky bar above the header. Collapsed: first line of the shared note. One click expands to full text (capped at 40vh from 1024 px wide, 25vh below that, then scrolls). "Proposal pending - review" button while a proposal exists; it collapses the bar, opens the edit form and scrolls to the section (scroll margin `--pinned-note-clearance`, 6rem). The toggle keeps keyboard focus after a re-render.
- Proposal diff: `sharedNoteDiffHtml()` now reuses `diffOps()` from the version diff (ADR 0050): word-level, same "+" underline and "-" strike-through markers, plus a legend. jsdiff script removed (unused).
- Diff box: `max-height: 60vh`, scrolls only beyond that. At 1280 the left edge is not covered (test checks `elementFromPoint`).
- Keep / edit / ignore unchanged. PUT /api/shared-note stays the only accept path.
- Tests: `tests/ui/test_0036_0041_pinned_note_and_proposal_diff.py` (8 tests). Backend: no change.
- Docs: `CONTEXT.md` (Pinned note), `agents/ui-inventory.md` section 14.
- Screenshots in `tasks/done/pin-shared-note-and-clearer-proposal-diff/`: pinned-collapsed-bottom.png, pinned-expanded-bottom.png, proposal-diff-1280.png.

## Review

Merge commit: ec56c10 (no ADR; template version 55, then 56 after rework).

| Round | Feature | Code | UI |
|---|---|---|---|
| 1 | Approved (UI tests not run) | Report not saved | Report not saved; round 2 shows defects were found (heading cut off after "Proposal pending - review", keyboard focus lost on the toggle) |
| 2 (8f2a02f) | - | Changes requested (id literal in CSS) | Approved (41 UI tests passed) |
| 3 (ad505f7) | - | Approved | - |

Rework: heading no longer hidden under the pinned bar after "Proposal pending - review"; the toggle keeps keyboard focus after re-render; the narrow-screen cap (25vh below 1024 px) was added and named (`--pinned-note-narrow-max-height`); the `.shared-note-section` class replaced the `notatka-wspolna` id literal in CSS; a 1000x720 test was added (8 tests).

Reports: [feature 1](pin-shared-note-and-clearer-proposal-diff/reviews/review-feature-1.md) (recovered from transcript), [code 2](pin-shared-note-and-clearer-proposal-diff/reviews/review-code-2.md), [code 3](pin-shared-note-and-clearer-proposal-diff/reviews/review-code-3.md), [UI 2](pin-shared-note-and-clearer-proposal-diff/reviews/review-ui-2.md). Screenshots: `pin-shared-note-and-clearer-proposal-diff/*.png`. Not recoverable: code 1 and UI 1 (no saved file, no final text in the transcript).

### Follow-ups

- Stacking with the sticky thread header: solved in `sticky-thread-header-and-toc-scroll-spy`.
- A diff of a long note with many removed lines shows many strike-through lines (correct but noisy).
- Old comments in `doc.html` about `Diff.diffLines()` (jsdiff, now removed) are still in the version history (optional).
