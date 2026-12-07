---
ui_principle: Touch target
adr: []
findings: []
severity: low
priority: P1
---

# Offset fixed tag popover from top at 375

## Problem
At 375 px the fixed tag popover has no top offset, so it sits at its static position in the lower part of the viewport and covers section content.

## Evidence
- UI review of close-other-tag-editors-when-one-opens (N4). It fits the viewport, so it is not blocking.

## Acceptance criteria
- [ ] At 375 px the popover has a defined top offset and sits next to its +tag button or at a fixed, predictable place.
- [ ] It stays inside the viewport (8 px margins) and does not hide the input it belongs to.
- [ ] A UI test checks the position at 375 px.

## Test plan
- Run the affected test file alone; backend `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`.

## Implementation
- `_template/doc.html` v118: the phone (`max-md`) popover no longer uses `top-auto`; it uses `top-[var(--tag-popover-top)]`. New `positionTagEditor()` sets `--tag-popover-top` when the editor opens and on window scroll and resize (`repositionOpenTagEditors()`). The popover sits `TAG_POPOVER_GAP_PX` (4) under its +tag button, or above it when it would not fit, and stays at least `TAG_POPOVER_VIEWPORT_MARGIN_PX` (8) inside the viewport. `tagEditorToggle(editor)` is the one place that finds the +tag button.
- `agents/ui-inventory.md` section 9 (Tags) updated; template history entry v118.
- New test `tests/ui/test_0051_tag_editor_popover_phone_position.py` (375x667, 8 sections, scrolled): popover inside 8 px margins, next to its button (gap <= 8 px) and not covering it, for the first, middle and last section; follows its button after a scroll.
- Tests run: the new file (4 passed); mutation (call to `positionTagEditor` removed in a copy): 3 failed; `test_0051_tag_editor_popover_fit.py`, `test_0051_one_tag_editor_open.py`, `test_0051_tag_editor_dismiss.py` pass; backend 629, scripts 172, scripts/bridges 117 passed; `tach check` OK. Not automated: screenshot review at 375, 768, 1440.
- Screenshots: `tasks/review/offset-fixed-tag-popover-from-top-at-375/screenshots/`.
- Open question: the popover is not clamped to the area under the sticky thread bar; it can sit under that bar when the +tag button is near the top edge and no room is below. Not seen in the tests.
- Limits: ADR none. Desktop (>= 768 px) is unchanged by this task.

## Rework round 1
- Merged `upgrade` (at v120); this task's template history entry is now v121 (header, history, ui-inventory renumbered).
- `positionTagEditor()` returns early when its +tag button is missing, like `closeOpenTagEditors()`.
- Tests: backend 651 passed, `tach check` OK; tag-editor UI files run one at a time, all passed.

## Review
Batch tag-popover-ui. Round 1: UI APPROVED; feature and code CHANGES REQUESTED (1 low: stray `md:shrink-0`). Round 2 (commit 3b8f658): feature APPROVED, code APPROVED (UI round 1 approval stands). Non-blocking notes: phone popover not clamped below the sticky bar; popover can overlap its own button when neither side has room; 768 px touch-target boundary (tests treat 767 as the last phone width); contrast test slow (about 100 s); new test constants mid-file. Reports and screenshots in `tasks/done/tag-popover-ui/`; the notes are filed as follow-ups in `tasks/todo/`.
Outcome: merged.
