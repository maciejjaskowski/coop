---
ui_principle: Contrast
adr: []
findings: []
severity: low
priority: P1
---

# Popover covers neighbouring plus tag at 768 and up

## Problem
At 768 px and wider an open tag editor popover sits under its +tag button and can cover the +tag button of the next section when sections are adjacent. A mouse click on the covered +tag hits the popover form.

## Evidence
- UI review of close-other-tag-editors-when-one-opens (N1), screenshot `tasks/done/close-other-tag-editors-when-one-opens/screenshots/blocked-en-1440-1.png`.

## Acceptance criteria
- [ ] At 768, 1280 and 1440 px the open popover does not cover the +tag button of the next section (reposition it, or add spacing).
- [ ] A click on the neighbouring +tag reaches that button.
- [ ] A UI test checks the two bounding boxes do not overlap.

## Test plan
- Run the affected test file alone; backend `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`.

## Implementation
- Cause (reproduced first, 6 red tests): sections that are collapsed sit only about 58 px apart (row to row), and the popover (76 px high, under the button) reached the next +tag button.
- `_template/doc.html` v119: from 768 px up the popover is one row (input, Save, Cancel), `w-96`, and sits beside its +tag button, vertically centred on the button row (about 44 px high, so it stays inside the gap). `positionTagEditor()` also sets `--tag-popover-side-left`: to the right of the button, or to the left of it when the right side would leave the viewport (8 px margin). The phone layout (fixed, stacked) is unchanged. The old `left-0 top-full mt-1` classes are gone.
- `agents/ui-inventory.md` (Tags editor) updated; template history entry v119.
- New test `tests/ui/test_0051_tag_editor_popover_clear_of_neighbour.py` (768, 1280, 1440; two adjacent collapsed sections): the two bounding boxes do not overlap; the next +tag is the element at its own centre; a click on the next +tag opens its editor and closes the first; with a long title at 768 the popover opens to the left and stays inside the viewport.
- `test_0051_tag_editor_popover_fit.py`: width constant now 384 and the test asserts "beside the button" (not "left edges equal").
- Tests run: new file 7 passed; mutations in a copy (popover moved back under the button: 3 failed; always open to the right: 1 failed); `test_0051_tag_editor_popover_fit.py` 7, `phone_position` 4, `one_tag_editor_open`, `tag_editor_dismiss` 7, `hostile_tags`, `tag_button_touch_target`, `test_0054_dynamic_strings.py` 26 passed; backend 629 passed; scripts/bridges 117; `tach check` OK. `scripts` has 2 failures in `test_gen_prioritized_csv.py` (CSV is stale, because the task left `tasks/todo/` and I must not edit `tasks/prioritized.csv`): the orchestrator regenerates the CSV when it moves the task.
- Screenshots: `tasks/review/popover-covers-neighbouring-plus-tag-at-768-and-up/screenshots/` (768, 1280, 1440).
- Open questions: none for the design; the Tags editor is now wider (384 px instead of 224 px) from 768 px up. Limit: if both sides lack room (very narrow tablet and a +tag button in the middle) the popover can overlap the button.

## Rework round 1
- Template history entry is now v122 after the merge of `upgrade` (v120).
- Removed the stray `md:shrink-0` from the note edit form's Save/Cancel div in `noteEditSectionHtml()` (a wrong-function match). `git diff upgrade` shows no `shrink-0` in the template. The tag editor's own Save/Cancel div does not need `shrink-0`: the one-row popover tests pass without it, so none was added.
- Tests: backend 651 passed, `tach check` OK; tag-editor UI files run one at a time, all passed. No UI test file covers the note edit form.

## Review
Batch tag-popover-ui. Round 1: UI APPROVED; feature and code CHANGES REQUESTED (1 low: stray `md:shrink-0`). Round 2 (commit 3b8f658): feature APPROVED, code APPROVED (UI round 1 approval stands). Non-blocking notes: phone popover not clamped below the sticky bar; popover can overlap its own button when neither side has room; 768 px touch-target boundary (tests treat 767 as the last phone width); contrast test slow (about 100 s); new test constants mid-file. Reports and screenshots in `tasks/done/tag-popover-ui/`; the notes are filed as follow-ups in `tasks/todo/`.
Outcome: merged.
