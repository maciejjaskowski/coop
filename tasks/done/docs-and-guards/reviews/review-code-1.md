# Code review 1: docs-and-guards (b08b60e..bf9d11b)

Verdict: APPROVED

Checks: see review-feature-1.md (all suites green apart from the 2 known stale-CSV failures; tach OK; UI test 2 passed; mutation checks all caught).

## REVIEW_CODE
- Comments in code: none added. New UI test has a module docstring (one line); other tests in the repo are free to keep it; low nit only.
- Magic constants: named (`MISSING_PREFIX`, `OVERRIDDEN_TIMING_MS`, `CONFIGURED_*_DELAY_MS`, `ENTRY_PRECEDING_LINE_END`). No new hardcoded timings; `index.html` still reads `UI_CONFIG.scroll_*`.
- ADR-numbered test names: wrap test uses `test_adr_0017_...` (ADR 0017 applies). Config timings and changelog tests have no ADR, so no number is right.
- Private cross-module imports: none (`from interactive_docs import storage`, `seeding`).
- coop-api.md / architecture.md flags: no API or flag change; architecture.md edits are wording only and match code.
- `OVERRIDDEN_LIST_POLL_MS` is still used elsewhere in test_ui_config_display_timings.py (3 hits): no dead constant.

## Findings (none blocking)
1. low: `CHANGELOG_ENTRY_PATTERN` hardcodes 5 leading spaces (`^ {5}v(\d+) ...`). Name the indent (`HEADER_ENTRY_INDENT`) or build the pattern from it.
2. low: `open_thread_in_split_pane` repeats `#doc-frame` inside a JS string while `FRAME` exists; build the script from `FRAME`.
3. low: the UI scroll-save test only records `setTimeout` delays; it does not prove the save ran. Acceptable (stated in task Limits).
4. low: the name `tall_section(_title)` takes an unused argument only to match the `seed_doc` callback; fine.
