# Feature review, round 2: escape-section-tab-title-and-ids

Commit 4bc4ecc. Verdict: **APPROVED**

## Round 1 findings
1. `updateActionPreview` oninput: fixed. Line 1148 uses `data-target-id="${escapeHtml(targetId)}"` and `this.dataset.targetId`.
2. `toggleHistoryPick` onchange: fixed. Line 1652 uses `data-target-id` and `this.dataset.targetId`.
3. `data-compose-for`: fixed. Line 991 uses `escapeHtml`. The lookup at line 3921 uses `CSS.escape`.
4. Preview id: fixed. Line 1151 uses `id="${escapeHtml(previewId)}"`. `getElementById` reads the raw string, so the lookup still works.

## Tests
- New file against the worktree: 5 passed. Backend: 299 passed, 1 skipped.
- New file against the previous `doc.html` (d2f7286, in a temp copy under $TMPDIR; no worktree file was changed): 1 failed, 4 passed. The failure is `test_hostile_section_id_in_comment_action_and_history_controls`, as expected. The other four tests already passed on d2f7286 because the round 1 fix covered their paths.

## Re-audit of inline handlers
`rg "on[a-z]+=...${"` without `escapeHtml` finds only these ids: entry (875, 876), note (1311, 1314, 1315, 1327), task (3466, 3469) and `openSearchResult(${i})` (an integer index). No section, tab, target or action id is left in an inline handler or an unescaped attribute.

## Follow-up
- `tasks/todo/escape-server-generated-ids-in-onclick.md` exists.
- ADR 0051 line 21 has the "Not sanitized and still open" entry for entry, note, task and pending-comment ids. It names the follow-up task.

Not staged, not committed.
