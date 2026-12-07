# Review feature 1: i18n-catalog-mechanism (commit e13bd52)

Reviewer checked the task file, ADR 0054 and `_template/doc.html` v69. Backend suite: 328 passed, 1 skipped. `tests/ui/test_0054_message_catalog.py`: 9 passed.

## Acceptance criteria
- Loader and `t(key)` in `_template/doc.html`: met (`MESSAGE_CATALOGS`, `catalogLanguage()`, `t(key, params)`).
- Order stored key > `navigator.language` > English: met. `catalogLanguage()` = `supportedLanguageOf(uiLanguage()) || supportedLanguageOf(navigator.language) || BASE_LANGUAGE`. Tests: browser language without stored key, stored key over browser language.
- Unsupported language skipped: met. Stored `de` in a `pl-PL` browser gives `pl`; a `de-DE` browser gives `en` (tests).
- English fallback for a missing key: met (`catalogEntry` tries the UI language, then `BASE_LANGUAGE`; test `missing_key_in_language_shows_english_text`).
- Key as last resort: met (`t('test.unknown')` returns the key).
- Plurals: met. `Intl.PluralRules(entry.language)`, categories one/few/many/other, fallback `other`. Polish tests: 1, 2, 5, 22, 12, 1.5; English: 1, 3. No hand-written rules.
- `DEFAULT_LOCALE` renamed `BASE_LANGUAGE`: met. `rg DEFAULT_LOCALE` finds no hit in code, docs or tests; CONTEXT.md uses "Message catalog" and "UI language" consistently.
- No string moved: met (`MESSAGE_CATALOGS = { en: {}, pl: {} }`; only the test seeds keys at run time).
- Comment time still follows the UI language: met (`uiLanguage()` unchanged, test passes).

## Notes (not blocking)
- `uiLanguage()` (comment time) returns the raw stored tag, for example `de`, while `catalogLanguage()` skips it. This fits ADR 0054 (dates use the language through Intl). Later tasks should keep the two on purpose.
- The global function name `t` is shadowed by local parameters named `t` (for example `taskRowHtml(t)`, `tabs.map(t => ...)`). A later string-move task must rename them before it calls `t()` inside them.

Verdict: APPROVED
