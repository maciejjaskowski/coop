# Feature review, round 2: tag-popover-ui (v121-v123)

Verdict: APPROVED

Checked: `git diff upgrade...HEAD -- _template/doc.html` contains only the three tasks' hunks (header, history, tagEditorHtml, toggle/position/close functions). No `md:shrink-0` in the diff; the note edit form is untouched. Round-1 finding 1 is fixed.
Template header = v123; history entries v121, v122, v123 ascend after v120. `agents/ui-inventory.md` mentions v121, v122, v123 and is in sync. `tests/test_template_version_tagging.py`: 7 passed.
Run: backend 651 passed; scripts 170 passed, 2 failed (known stale CSV); scripts/bridges 117 passed; `tach check` OK.
UI (one file at a time): toggle_link 3, clear_of_neighbour 7, phone_position 4: all pass (one-row popover works without `shrink-0`).
Mutants (minimal copy, deleted after, each run twice): remove CSS.escape -> 1 failed (hostile test); remove escapeHtml on data-tag-editor-for -> 1 failed. Both killed.

1. [ok] Round-1 findings 1, 5 (null guard), 6 (hostile id test) closed.
2. [low, carried] Phone popover not clamped under sticky thread bar; both-sides-no-room fallback. Follow-up tasks, not blocking.
