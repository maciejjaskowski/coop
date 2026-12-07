# Code review 1: move-display-timings-to-config-yaml

Verdict: CHANGES REQUESTED (one small test gap; everything else clean)

Runs: backend 505 passed; scripts 149 passed; bridges 110 passed; `tach check` OK. UI (alone): test_0053_failed_save_toast_dismiss 21 passed, test_0017_persist_drafts 16 passed, test_0050_history_search 9 passed.

Checks: no new comments (old `METRICS_POLL_MS` cadence comment was removed with its constant; references to old names inside the template history block are excepted); no magic constants left in `doc.html` for these timings; `agents/coop-api.md`, `agents/architecture.md`, `agents/ui-inventory.md`, `CONTEXT.md` in sync; placeholder lists in three existing tests extended.

Mutation checks (git archive copy, each run twice):
- default `tasks_poll_ms` 5000 to 5001: killed.
- remove `UI_CONFIG` injection: killed (2 tests).
- re-add `const POLL_MS`: killed (no `*_MS` constants test).
- template swaps `UI_CONFIG.poll_ms` for `UI_CONFIG.notes_poll_ms` in `poll()`: SURVIVED (10 passed twice).

Findings:
1. Test gap: no backend test checks that the template reads the right key. A typo like `UI_CONFIG.pol_ms` gives `setTimeout(fn, undefined)`, a 0 ms hot loop, and only slow UI tests could notice. Add to `tests/test_ui_config_display_timings.py` a test that every `UI_CONFIG.<name>` used in the template is a field of `UiConfig` and every field is used at least once.
2. Minor: test file name has no ADR number; acceptable since task is `adr: none` (matches `test_doc_html_template_copy.py`).
3. Minor: `UiConfig` fields have no `Field(ge=1)` bound, unlike `SlugConfig`/`HistoryConfig`; `poll_ms: 0` by env would hot-loop. Optional.
