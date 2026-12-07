---
ui_principle: Consistency
adr: [adr/0054-full-i18n-message-catalog.md]
findings: []
severity: medium
---

# Catalog mechanism: loader, t(key), English fallback, language resolution

## Problem
The UI has no message catalog. ADR 0054 decides on one catalog per language (`pl`, `en`). The mechanism must exist before any string moves. Part 1 of 7 of the former `full-i18n`. Source: product owner decision of 2026-12-06 (`agents/prd.md` 4.5). Languages: `pl` and `en` only (ADR 0054).

## Acceptance criteria
- [ ] A catalog loader and a `t(key)` function exist in `_template/doc.html` (ADR 0054).
- [ ] Language resolution order: `localStorage["interactive-doc-lang"]`, then `navigator.language`, then English.
- [ ] A key that a language lacks shows the English text.
- [ ] The constant `DEFAULT_LOCALE` (near `UI_LANGUAGE_KEY`) is renamed to match the ADR and `CONTEXT.md`.
- [ ] Languages: `pl` and `en` only. Plurals through `Intl.PluralRules` (Polish: one/few/many/other), no hand-written rules.

## Test plan
- UI: with no stored key, `navigator.language` decides; with a stored key, the stored key decides.
- UI: remove a key in a test catalog; the English text shows.
- Unit: `t(key)` with a plural count in Polish (one, few, many, other).

## Notes
- None (first task).
- Split from the former `full-i18n` task.

## Implementation
- `_template/doc.html` (version 69): `MESSAGE_CATALOGS` (`en`, `pl`, both empty: no string moves in this task), `catalogLanguage()` (stored key, then `navigator.language`, then English; a language without a catalog is skipped), `t(key, params)` with `{name}` placeholders, English fallback, the key itself when no catalog has it, and `Intl.PluralRules` plural entries (`one`/`few`/`many`/`other`, fallback `other`).
- `DEFAULT_LOCALE` is renamed `BASE_LANGUAGE`. `uiLanguage()` stays the `Intl` argument for the comment time.
- `CONTEXT.md`: new term "Message catalog"; "UI language" lists the English fallback and the supported languages.
- Tests: `tests/ui/test_0054_message_catalog.py` (9 tests, real browser with `pl-PL`, `en-US`, `de-DE` contexts: language order, stored key, fallback, missing key, Polish and English plurals). They seed test keys at run time. Backend suite: 328 passed, 1 skipped.
- Open questions: no screenshots (no UI-visible change). The language switcher and the string moves are later tasks.
- Known limitations: the catalogs are empty until the next tasks move strings.

## Review
Round 1: feature APPROVED, UI APPROVED, code CHANGES REQUESTED (commit e13bd52). Blocking: stale "full i18n planned" wording in docs; one surviving mutant (plural entry without the needed category); `name in params` in `t()`; missing note that `t()` returns plain text (ADR 0051 escaping). Low: local parameters named `t` shadow the global `t()`.
Round 2 (commit c945272): code APPROVED. Docs reworded, test `test_plural_entry_without_needed_category_uses_other` added (mutant killed), `Object.hasOwn(params, name)`, "Message catalog" section in `agents/dev-practices.md`. The shadowing of `t` stays for the string-move tasks. Reports in `tasks/done/i18n-catalog-mechanism/reviews/`, screenshots in `tasks/done/i18n-catalog-mechanism/screenshots/`.
Non-blocking notes:
- `uiLanguage()` (comment time) returns the raw stored tag while `catalogLanguage()` skips unsupported languages; this is on purpose (ADR 0054). Later tasks keep both.
- Template history: this task was v69 on its branch; renumbered to v72 after the merge of `upgrade` (v71).
