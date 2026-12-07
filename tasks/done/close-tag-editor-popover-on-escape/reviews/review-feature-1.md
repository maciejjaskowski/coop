# Feature review 1: close-tag-editor-popover-on-escape (bb1a979)

## Acceptance criteria
- Esc closes the open popover and focuses `+tag`: MET (test_escape_closes_the_editor_and_focuses_the_tag_button; also from the input).
- Click outside closes it: MET (test_click_outside_closes_the_editor, click on #thread-bar).
- Cancel and `+tag` still close it: MET (two tests; they pass with and without the fix, as regression guards).

## Test plan
Plan asks Esc and click-outside UI tests: present, plus 5 extra tests.

## Verification by reviewer
- New file: 7 passed. test_0051_tag_editor_popover_fit.py: 7 passed. Backend: 370 passed.
- Mutation (git archive copy in $TMPDIR, keydown and click listeners removed): 3 failed (both Escape tests, click outside), 4 passed (guards). The new tests do detect the missing fix.

## Non-blocking notes
- A click on another section's `+tag` button, drag handle, change marker or resolve toggle does not close an open popover (they stop propagation). Two popovers can be open. Outside the stated criteria; consider a follow-up task.
- Template version v84 vs upgrade v83: merge agent renumbers.

APPROVED
1. No blocking findings.
