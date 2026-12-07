---
ui_principle: No surprises
adr: []
findings: []
severity: low
---

# Close other tag editors when one tag editor opens

## Problem
A click on a +tag button toggles its own editor only. Two tag editor popovers can be open at the same time.

## Evidence
Review of `close-tag-editor-popover-on-escape` (batch 14).

## Acceptance criteria
- [x] Opening a tag editor closes every other open tag editor.
- [x] A UI test opens two editors in turn and sees that only one stays open.
- [x] The template version and the changelog are bumped.

## Test plan
- The affected UI test file passes when run alone, 5 times in a row.

## Notes
- Non-blocking follow-up from the batch 14 reviews.

## Implementation
- `_template/doc.html` (version 99, renumbered from 97 at merge): `toggleTagEditor()` calls `closeOpenTagEditors(false)` before it opens a hidden editor, so opening one tag editor closes every other. Closing an editor (Cancel, +tag on an open editor) is unchanged. Version history entry v97 added.
- Test: `tests/ui/test_0051_one_tag_editor_open.py` opens the editors of two sections in turn (both orders) and asserts that exactly one stays open. It fails without the change (2 failed) and passes with it. Screenshot tests run only when `TAG_EDITOR_SHOTS` is set.
- Screenshots: `tasks/review/close-other-tag-editors-when-one-opens/screenshots/` (375, 768, 1440).
- `agents/ui-inventory.md` (tag editor entry) updated.
- Tests run: new file 5 times in a row (2 passed each time), `test_0051_tag_editor_dismiss.py`, `tests/test_template_version_tagging.py`.
- Open questions: none. Known limitations: none. No ADR (adr: none).

## Review
- Round 1 (bd77004): feature, code and UI APPROVED in one round. Non-blocking UI notes: popover covers the neighbouring +tag at 768 and up (N1), fixed popover has no top offset at 375 (N4), placeholder contrast (N3, covered by raise-remaining-slate-400-text-contrast).
- Merged at template v99 (renumbered from v97). Reports in `tasks/done/close-other-tag-editors-when-one-opens/reviews/`.
