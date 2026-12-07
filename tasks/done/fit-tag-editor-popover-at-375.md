---
ui_principle: No surprises
adr: [0051]
findings: []
severity: low
---

# Fit the tag editor popover at 375 px

## Problem
At 375 px the tag editor popover is clipped at the right edge of the viewport. The same on the `upgrade` baseline.

## Acceptance criteria
- [ ] At 375 px the open tag editor is fully inside the viewport.
- [ ] Layouts at 768 and above do not change.

## Test plan
- UI test: open the tag editor at 375x800; its bounding box right edge <= viewport width.

## Implementation
- What changed: `_template/doc.html` v76. The tag editor popover gets `max-md:fixed max-md:left-2 max-md:right-2 max-md:top-auto max-md:w-auto`. Below 768 px it spans the viewport with 8 px margins. At 768 px and above it stays `w-56` under the `+tag` button. `agents/ui-inventory.md` updated.
- Tests: new `tests/ui/test_0051_tag_editor_popover_fit.py` (375 px with 0 and 3 tags: inside viewport; 768 and 1440 px: width 224 and left edge equal to the `+tag` button). The 375 px tests failed first (right edge 491 px), now pass. Backend suite: 359 passed, 1 skipped. The venv has no playwright, so UI tests ran with `uv run --with playwright`.
- Screenshots: `screenshots/tag-editor-375.png`, `screenshots/tag-editor-768.png`.
- Rework 1: the 224 width is now `POPOVER_WIDTH_PX`; the test docstring is removed. Below 768 px the input, Save and Cancel get `max-md:min-h-[var(--touch-target-phone)]` (Save and Cancel also min-w). Three new touch-target tests failed first, then passed. Template stays v76 (upgrade is v75).
- Esc to close: not in the acceptance criteria, so not implemented. Follow-up needed.
- Known limitations: the fixed popover does not follow the page on scroll (pre-existing behaviour class); the 1440 px long-tag clip is pre-existing.
- Known limitation: at 375 px the popover covers content under the section header while open (it is a popover).
- Open questions: none.

## Review
Round 1 (commit c2a27e3): feature APPROVED, code CHANGES REQUESTED (magic number 224 in the test), UI CHANGES REQUESTED (input, Save and Cancel below 44 px at 375).
Round 2 (commit c4f8ccd): feature APPROVED, code APPROVED, UI APPROVED. Reports in `tasks/done/fit-tag-editor-popover-at-375/reviews/`.
Evidence: `tests/ui/test_0051_tag_editor_popover_fit.py` 7 passed; mutations (all `max-md:` classes removed; touch-target classes removed) fail the matching tests; backend 359 passed. UI review measured at 375: popover x 8..367, input 341x44, Save 52x44, Cancel 44x44, no horizontal scroll; at 768/1280/1440 boxes identical to `upgrade`. Screenshots in `tasks/done/fit-tag-editor-popover-at-375/screenshots/`.
Merge: template renumbered v76 -> v79 (upgrade was at v78), changelog oldest first (v76-v78 from upgrade, then this change as v79). No version mention in `agents/ui-inventory.md` or tests needed a change.
Not blocking, owner decision: at exactly 768 px the controls keep desktop sizes (`max-md` is below 768 px, the rule says up to 768 px).
Follow-ups: `close-tag-editor-popover-on-escape` (Esc and click outside do not close the popover, also on `upgrade`); `gitignore-egg-info-directory`. Fixed popover at 375 does not follow page scroll (info, not filed).
