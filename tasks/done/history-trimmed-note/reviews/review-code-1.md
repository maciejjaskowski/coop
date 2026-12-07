# Code review 1: history-trimmed-note (a1a4594)

Verdict: APPROVED

## Checks
- Comments: none in added Python or JS. The v66 changelog block in `_template/doc.html` follows the existing template convention. OK.
- Magic constants: note text is `HISTORY_TRIMMED_NOTE_TEXT`; limit comes from `history.max_entries` (config.yaml + env override) via the API. Test constants are named. OK.
- Docs: `agents/coop-api.md` (new `max_entries`), `agents/ui-inventory.md` (trimmed note), `CONTEXT.md` (History term), template version 66 all match the code. `agents/architecture.md` has no flag for this; no change needed.
- Escaping (ADR 0051): note text goes through `escapeHtml`; ids use `escapeHtml`/`encodeURIComponent`. OK.
- Test names: `test_0050_*` match ADR 0050. OK.
- Types: `HistoryListResponse.max_entries: int` is a pydantic field. OK.

## Tests
- `.venv/bin/python -m pytest -q -p no:tach`: 323 passed, 1 skipped.
- UI tests (`-m ui`, playwright installed in a scratch dir via PYTHONPATH, not in the repo): 6 passed.
- Mutation check (temp copy only, worktree untouched):
  - `>= limit` -> `> limit`: 2 UI tests fail. Killed.
  - drop `limit > 0` guard: 2 UI tests fail. Killed.
  - ignore API value (`historyLimit.value = 0`): 2 UI tests fail. Killed.
  - hard-code `max_entries=200` in `history.py`: 1 backend test fails. Killed.

## Minor notes (not blocking)
1. `agents/coop-api.md`: the sentence "it lists that section's versions" now runs straight into the JSON shape with no colon. Add ":" for readability.
2. `historyHtml` calls `loadHistoryLimit` (a fetch side effect) inside a render function. It is guarded by `requested`, and a failed fetch is retried on the next render. Acceptable; a later refactor could move it to page init.
3. Known limitation (documented in the task): a target with exactly `max_entries` versions that was never trimmed also shows "may have been removed". Wording ("may") covers it.
