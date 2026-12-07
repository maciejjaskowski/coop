# Review code 1: i18n-catalog-mechanism (commit e13bd52)

Checked against `agents/REVIEW_CODE.md`.

## Findings
1. Docs out of sync (blocking). Text still says "full i18n planned" after ADR 0054 is accepted and the mechanism exists:
   - `agents/ui-inventory.md` line 379 (treats the i18n requirement as open) and line 384 (`localStorage["interactive-doc-lang"] (key confirmed ...; full i18n planned), then navigator.language`). It also lacks the English fallback and the message catalog.
   - `adr/0017-optimistic-client-side-echo.md` line 50 and `agents/prd.md` lines 476-477 say "full i18n planned".
   Update `ui-inventory.md` (message catalog, `t()`, order stored key > browser > English, pl and en). In 0017 and prd.md, say "see 0054" without "planned".
2. Mutation check, one surviving mutant (blocking, small). On a temp copy of the template, 6 mutants:
   - swap stored key and `navigator.language`: killed
   - drop the English fallback entry in `catalogEntry`: killed
   - drop the `navigator.language` step: killed
   - `Intl.PluralRules("en")` instead of the UI language: killed
   - `return ""` instead of the key: killed
   - remove `?? entry.value[PLURAL_FALLBACK_CATEGORY]`: SURVIVED (9 passed). No test has a plural entry that lacks the needed category. Add a test: a plural key with only `other` and count 1 or 5 gives the `other` text.
3. `name in params` in `t()` (low). `{constructor}` or `{toString}` in a catalog text would insert inherited function text. Use `Object.hasOwn(params, name)`, as the rest of the code does.
4. XSS (ADR 0051 pattern). `t()` is not used anywhere yet, so no `innerHTML` sink exists today. `t()` returns plain text and puts params in without escaping. It is safe only if every later caller uses `textContent` or runs `escapeHtml` on the result and on params that hold user text. No document says this. Add one sentence to ADR 0054 or `agents/dev-practices.md`: "t() returns plain text; escape at the innerHTML insertion with escapeHtml". Not blocking for this task; needed before the string-move tasks.
5. Name shadowing (low). Local parameters named `t` (lines 1805, 2115, 2216, 3543 and more) hide the global `t()`. Rename them in the string-move tasks.

## Passed
- No code comments added (the version-history HTML comment follows the file convention).
- No magic constants: `UI_LANGUAGE_KEY`, `BASE_LANGUAGE`, `MESSAGE_CATALOGS`, `PLURAL_FALLBACK_CATEGORY`, `PLACEHOLDER_PATTERN` are named. `"interactive-doc-lang"` appears once in the template (as `UI_LANGUAGE_KEY`). The language list is the keys of `MESSAGE_CATALOGS` (no second list). Minor: the `"-"` separator in `supportedLanguageOf` has no name.
- `DEFAULT_LOCALE` is gone everywhere.
- Test file `test_0054_message_catalog.py` matches ADR 0054; test seeds use named constants.
- `agents/coop-api.md`: no API change, in sync. `agents/architecture.md`: lists ADR 0054 Accepted; no implementation flag changes.
- Template version bumped to 69 with a history line. Tests: 328 passed, 1 skipped; UI file 9 passed.

Verdict: CHANGES REQUESTED
