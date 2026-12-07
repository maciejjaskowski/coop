---
ui_principle: Keyboard access
adr: []
findings: []
severity: medium
---

# Close the tag editor popover on Esc and on click outside

## Problem
The tag editor popover does not close when the reader presses Esc. A click outside the popover also did not close it in 3 tries (at 375 and 768 px), on both `upgrade` and the `fit-tag-editor-popover-at-375` branch. Only Cancel and the `+tag` button close it. Seen by the UI reviewers of `fit-tag-editor-popover-at-375`.

## Acceptance criteria
- [ ] Esc closes the open tag editor popover and returns focus to the `+tag` button.
- [ ] A click outside the popover closes it.
- [ ] Cancel and the `+tag` button still close it.

## Test plan
- UI test: open the editor, press Esc, assert the form is hidden. Open it again, click outside, assert the form is hidden.

## Implementation
- `_template/doc.html` v84: `closeOpenTagEditors(returnFocus)` hides every open `form[id^='tag-editor-']`. A document `keydown` listener calls it on Escape and focuses the `+tag` button (the form's previous sibling). A document `click` listener calls it without moving focus; the `+tag` button and the popover already stop their own click propagation, so Cancel and `+tag` still toggle.
- Tests: `tests/ui/test_0051_tag_editor_dismiss.py` (7 tests: Escape closes and focuses `+tag`; Escape from the input; click outside closes; click inside stays open; Cancel; `+tag`; Escape with no editor leaves focus untouched).
- Docs: `agents/ui-inventory.md` section 9 Keyboard bullet.
- Screenshots at 375, 768 and 1440 px (open and after Escape) in `tasks/review/close-tag-editor-popover-on-escape/screenshots/`.
- Results: the new file and `test_0051_tag_editor_popover_fit.py` pass (7 each); backend suite 370 passed.

## Review
Round 1: feature APPROVED, code APPROVED, UI APPROVED. Reports in `tasks/done/close-tag-editor-popover-on-escape/reviews/`.
Honest notes: the UI reviewer could not run the new test file (the venv lacked playwright). The feature and code reviewer ran it 7/7, with a mutation check. Follow-ups `close-other-tag-editors-when-one-opens` and `find-tag-editor-button-by-data-attribute` (`closeOpenTagEditors` uses `previousElementSibling`).
