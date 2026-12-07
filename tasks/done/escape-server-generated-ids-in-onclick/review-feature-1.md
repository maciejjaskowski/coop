# Feature review 1: escape-server-generated-ids-in-onclick (HEAD 76fb67f)

Verdict: APPROVED

## Acceptance criteria
- No entry, note, task or pending id in an inline handler string: met. Ids ride in `data-*` attributes escaped with `escapeHtml`; handlers read `this.dataset` (doc.html:878-879, 1317-1318, 1330, 3469; note drag handle via dragHandleHtml at :1077).
- Escaped attributes: met (`data-pending-id`, `data-note-id`, `data-section-id="note:..."`, `data-task-id`).
- UI test with hostile ids: met (see below).
- Normal behaviour unchanged: met (test_0017_offline_outbox 2 passed, test_0051_section_tab_titles_and_ids 5 passed).

## Live check (throwaway hub 8301, temp data dir, stopped by PID; hub 8161 untouched)
Hostile id used for note, task, pending entry: backtick, `'`, `"`, `<b>`, `)`, `(`, `<img src=zz onerror=window.X=2>`, `');window.X=1;`.
- After load and after all actions: window flags unset, 0 `img[onerror]`, only dialog was the expected "Delete this note?".
- Pending: copy text put "pend" in clipboard; retry now sent the comment (status sent).
- Note: drag handle rendered, Edit then Save wrote notes.json, Delete emptied notes.json.
- Task: done set status `done` in tasks.json.
Note: ids containing `/` cannot reach REST routes (my first run with `//` failed at Edit; same known limitation as the task file). Not a regression; no script ran.

## Inline handler hunt (_template/doc.html, index.html, archive.html)
No inline handler interpolates a server-provided string. Remaining interpolations are numeric/local only:
- doc.html:1650 `compareWithCurrent(this.dataset.targetId, ${v.index})` and :1655 `toggleHistoryPick(..., ${v.index})`: v.index is a client-built array index.
- doc.html:1899 `openSearchResult(${i})`: loop counter.
All other handlers (878-879, 992, 1021-1029, 1077, 1145-1158, 1317-1335, 1764, 1779, 1824, 2055-2060, 2144, 3469, 3634, 3651) use `this.dataset.*` with escapeHtml'd attributes. Static handlers (667, 685, 936, 994, 1263-1270, 1403-1410, 2262-2392, 2483, 4149) have no interpolation. index.html:167/172 (`frame.onload`) are JS assignments with no server data. No `javascript:` URLs anywhere; archive.html:40 and index.html:87 use `encodeURIComponent(d.slug)` / `escapeHtml`.

## Tests
- Backend `.venv/bin/python -m pytest -q -p no:tach`: 308 passed, 1 skipped.
- UI (need `-m ui` since pytest.ini addopts is `-m "not ui"`; run with the playwright python): test_0051_server_generated_ids_in_handlers 3 passed; test_0017_offline_outbox 2 passed; test_0051_section_tab_titles_and_ids 5 passed.
- Old doc.html (HEAD~1 copy in /tmp/claude/old-rev, worktree untouched): all 3 new tests FAIL. Confirmed.

## Findings (ranked, none blocking)
1. (low, out of scope, follow-up task) doc.html:2039 `tagChips` interpolates `${t}` unescaped into element text, and tags are unvalidated `list[str]` (models.py:165, 389, 610). A hostile tag in state.json or via /api/tags injects HTML (stored XSS, not an inline handler). Other unescaped interpolations of enum-like values: doc.html:924 `entry.agent_state` in a data attribute (guarded by the AGENT_STATE_LABELS lookup, so safe today), :2103 `${value}`, :3594 `statusMeta.label` (look internal). Recommend a follow-up task to escape tags.
2. (info) UI tests are skipped by default via `-m "not ui"`; reviewers must pass `-m ui`.
