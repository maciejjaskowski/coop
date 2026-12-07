# Code review 1 - batch sensitive-store-and-test-naming

Verdict: CHANGES REQUESTED (small, naming only)

Checked OK: no new code comments (only template history); no magic constants left in touched tests; literal `t()` keys unchanged; template header 128 == highest history entry, v127 then v128 ascending; script-order lists updated in both `tests/test_replace_document_write_in_page_script_loading.py` and the UI copy; `tests/test_0054_catalog_keys.py` regex uses `tHtmlParams`; docs/ui-inventory and dev-practices in sync; no `tMarkup` left outside `tasks/` and the history notes; no private cross-module imports (`draft_timing` is a shared test helper). `agents/coop-api.md` and architecture flags are not affected.

Findings:
1. Test file name carries the wrong ADR: `tests/test_0017_draft_clock_pause_offset.py` is about drafts (ADR 0052; ADR 0017 is optimistic client echo; the test name and docstring already say 0052). Rename to `tests/test_0052_draft_clock_pause_offset.py`. The implementer flagged this as an open question; REVIEW_CODE requires file names to match ADR numbers.
2. Leftover old name in `tests/ui/test_0054_dynamic_strings.py`: the Python helper `tmarkup(page, html_params)` was not renamed (the three tests were). Rename to `thtmlparams` or `t_html_params` so the task criterion "one name" holds in tests.
3. (Minor) New tests in `tests/ui/test_0052_sensitive_mode_thread_switch.py` and the new test in `test_0052_sensitive_note_in_thread_bar.py` have no ADR token in the test name, unlike the new 0017 test (`adr_0052`). The file names carry 0052, so acceptable; optional.
4. (Minor) `tests/draft_timing.py` is imported by bare module name through the `tests/conftest.py` path: acceptable, but it is a new import-path dependency to remember.
