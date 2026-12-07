# Code review 1: i18n-move-dynamic-strings (commit 36580d0)

Verdict: CHANGES REQUESTED

## Blocking
1. B1. `tMarkup` has no test, and the escaping can be removed without any test failing. I removed `escapeHtml` from `tMarkup` in a `git archive` copy: backend static tests (6) and all 15 UI tests in `test_0054_dynamic_strings.py` still pass. ADR 0051 and dev-practices say escaping is the contract of this helper. Add tests (UI `page.evaluate`) for hostile input: HTML in the catalog text path (for example a `{count}` or key text), `$&`/`$1` patterns and `{to}` inside an html param value (must come through literally, no second expansion), and a hostile `author`/section title through `history.by_author` and `resolve.save_failed`. The test `test_failed_resolve_message_is_polish_and_escapes_title_adr_0054` has "escapes_title" in its name but uses the plain title `Alpha`; it should use a hostile title or be renamed.

## Checked and fine
- tMarkup logic reviewed by hand: catalog text escaped, then one-pass `replace` with a function (no `$` expansion, no re-expansion). Both callers pass `escapeHtml(...)` / `tHtml(...)` results. Safe as written. Only `count` is passed to `t()`, so user text never enters the unescaped path.
- Other new dynamic sinks use `tHtml`, `escapeHtml(...)`, or `textContent` (`resolve-save-error`, attach error, listener items). `agentStateLabel`, `savedLabel`, `versionLabel` are now escaped at insertion.
- No code comments added (only the template history block and the module docstring line in tests). Template header v92 renumbering is not a finding.
- No magic constants: `MARKUP_COUNT_PARAMETER` is named; catalog keys carry the strings.
- Docs in sync: `agents/ui-inventory.md`, `agents/prd.md` 4.5, `agents/dev-practices.md` (tMarkup rule), `CONTEXT.md` ("saving…"). No API or architecture flag change, so `coop-api.md` and `architecture.md` need nothing.
- Test names carry `adr_0054`; file names match ADR 0054. en/pl key parity 177/177.
- `tests/ui/test_0053_resolve_section_action.py` edit follows the removed constant; fine.
- `git status` clean; no stray files.

## Non-blocking
1. N1. `PLURAL_KEYS` omits `time.age_days` (pl plural) in `tests/test_0054_no_dynamic_literals.py`.
2. N2. `POLISH_DAYS_AGO` cannot distinguish few/many/other (all "dni"); a hard-coded `PluralRules("en")` mutant passes that test.
3. N3. `code_after_catalogs()` in the static test does a double split that is hard to read; a named helper for "code outside the catalogs" would be clearer.
4. N4. `test_0051_server_generated_ids_in_handlers.py::test_hostile_pending_id_copies_and_retries_without_running_script` fails on base aa5c60a too (not this task). Track separately.
