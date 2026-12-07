# Code review 2: i18n-move-dynamic-strings (commit d4b6993)

Verdict: APPROVED

## Round 1 findings
- B1 fixed. New UI tests: `test_tmarkup_escapes_html_in_the_catalog_text_adr_0054`, `test_tmarkup_keeps_dollar_patterns_literal_adr_0054` (`$& $1 $$` and backtick pattern), `test_tmarkup_does_not_expand_a_placeholder_inside_an_html_param_adr_0054` (`{to}` in an HTML param), `test_hostile_author_in_a_search_result_is_text_adr_0054` (`history.by_author` via `searchMatchHtml`), `test_failed_resolve_message_shows_a_hostile_title_as_text_adr_0054` (`resolve.save_failed`; asserts no `img` and no `window.pwned`). The old test is renamed `test_failed_resolve_message_is_polish_adr_0054`.
- Mutation check on `git archive` copies (outside the worktree):
  - `tMarkup` without `escapeHtml`: 3 failed, 19 passed (the three `tmarkup` tests).
  - Extra mutant, per-param string `replace` instead of the one-pass function replacer: the `$`-pattern and `{to}` tests fail; the escape test passes (correct).
- N1 fixed: `POLISH_DAYS_AGO_SAME_FORM_AFTER_ONE` says what the table can and cannot prove.
- N2 fixed: `time.age_days` is in `PLURAL_KEYS`.
- N3 fixed: `code_outside_catalogs()` uses `code_before_catalogs` and `code_after_catalogs`; `CATALOGS_START` is a named constant.
- N4 (test_0051 failure on base) is a separate follow-up, not part of this task.

## Checked and fine
- `tMarkup` unchanged and safe: catalog text escaped, then one-pass replacer with `Object.hasOwn`; only `count` reaches `t()`.
- Rework changes: `data-i18n-text="search.failed"` on the failed-search div, `history.previous_versions` key in en and pl, `"Previous versions ("` added to `REMOVED_LITERALS`. `KEY_SHAPE` now accepts upper-case letters; fine.
- No code comments added in the rework. No new magic constants (test constants are named at the top of the file).
- No API or architecture flag change in the rework; `coop-api.md` and `architecture.md` need nothing new.
- Test file names carry ADR 0054; test names carry `adr_0054`.
- Tests: `pytest -q -p no:tach --ignore=tests/ui` 440 passed, 7 failed (all `tests/test_token_usage.py`, `PermissionError: Operation not permitted` on a local socket in my sandbox; not code related; the implementer reports 447 passed outside it). `pytest -q scripts` 110 passed, 1 failed (same socket `PermissionError`). UI `test_0054_dynamic_strings.py`: 22 passed (sandbox off).

## Non-blocking
1. Nit. The `tmarkup` test helper writes `MESSAGE_CATALOGS.en[...]` in the page. Fine (page is per test); a name like `tmarkup_with_catalog_text` would say it more clearly.
