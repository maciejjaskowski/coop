---
ui_principle: Consistency
adr: []
findings: []
severity: low
priority: P2
---

# Find the +tag button of a tag editor by a data attribute

## Problem
`closeOpenTagEditors()` in `_template/doc.html` finds the +tag button with `previousElementSibling` of the editor form. A markup change can break this silently.

## Evidence
Code review of `close-tag-editor-popover-on-escape` (batch 14).

## Acceptance criteria
- [ ] The +tag button and its editor are linked by a data attribute (for example `data-tag-editor-for`), not by DOM order.
- [ ] Escape still returns focus to the +tag button (existing test stays green).
- [ ] The template version and the changelog are bumped.

## Test plan
- The affected UI test file passes when run alone, 5 times in a row.

## Notes
- Non-blocking follow-up from the batch 14 reviews.

## Implementation
- `_template/doc.html` v120: the +tag button carries `data-tag-editor-for="<section id>"`; `tagEditorToggle(editor)` (the only place that finds the button, used by Escape focus return and by `positionTagEditor()`) now does `querySelector('button[data-tag-editor-for="<CSS.escape(id)>"]')` instead of `previousElementSibling`. Escape still returns focus to the +tag button.
- `agents/ui-inventory.md` (Tags keyboard) updated; template history entry v120.
- New test `tests/ui/test_0051_tag_editor_toggle_link.py`: the attribute equals the editor's section id; with a span inserted between button and form and focus blurred, Escape focuses the +tag button.
- Tests run: new file 5 times in a row, 2 passed each time; mutation in a copy (back to `previousElementSibling`): 1 failed; `test_0051_tag_editor_dismiss.py` 7, `phone_position` 4, `clear_of_neighbour` 7 passed; backend 629, scripts/bridges 117, `tach check` OK. `scripts` run in task 2: only the stale prioritized.csv tests fail, because the orchestrator owns the CSV.
- Screenshot: `tasks/review/find-tag-editor-button-by-data-attribute/screenshots/` (no visible change; a regression check at 1280).
- Open questions: none. Limit: a section id with a quote is escaped by `CSS.escape`; ids come from the server (ADR 0051).

## Rework round 1
- Template history entry is now v123 after the merge of `upgrade` (v120).
- `tagEditorToggle` is renamed `tagEditorToggleButton` (it returns a button); all callers and the history text are updated.
- New test `test_hostile_section_id_keeps_button_link_and_position_working` seeds the section id `a"b<c>'d`. Mutation checks: removing `CSS.escape` gives 1 failed; removing `escapeHtml` on `data-tag-editor-for` gives 1 failed.
- Tests: toggle_link file 3 passed.

## Review
Batch tag-popover-ui. Round 1: UI APPROVED; feature and code CHANGES REQUESTED (1 low: stray `md:shrink-0`). Round 2 (commit 3b8f658): feature APPROVED, code APPROVED (UI round 1 approval stands). Non-blocking notes: phone popover not clamped below the sticky bar; popover can overlap its own button when neither side has room; 768 px touch-target boundary (tests treat 767 as the last phone width); contrast test slow (about 100 s); new test constants mid-file. Reports and screenshots in `tasks/done/tag-popover-ui/`; the notes are filed as follow-ups in `tasks/todo/`.
Outcome: merged.
