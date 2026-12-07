# Code review 2 - batch sensitive-store-and-test-naming

Verdict: APPROVED

Checked:
1. Finding 1 fixed: `tests/test_0017_draft_clock_pause_offset.py` renamed to `tests/test_0052_draft_clock_pause_offset.py` (pure rename); no stale references outside `tasks/`; task note updated.
2. Finding 2 fixed: helper `tmarkup` renamed to `t_html_params` in `tests/ui/test_0054_dynamic_strings.py`; no `tmarkup` left outside `tasks/`; only the template history note keeps `tMarkup`.
3. Finding 3 (optional) done: `adr_0052` suffix added to the tests in both 0052 sensitive UI files.
4. No regressions: `pytest tests/test_0052_draft_clock_pause_offset.py` 1 passed; `tach check` valid. No UI run needed (rename-only changes). No new code comments. Docs unchanged and in sync.

Notes (not findings): template v127/v128 claims are renumbered at merge.
