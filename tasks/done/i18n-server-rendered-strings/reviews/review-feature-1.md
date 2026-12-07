# Feature review 1: i18n-server-rendered-strings (b935c11)

Verdict: APPROVED

## Checked
- Acceptance 1 (every server-rendered string uses the catalog): list (`index.html`), archive (`archive.html`), not-found (`_template/not-found.html`) and the seed sections of `POST /api/docs` use catalog keys. I found no literal user-visible English left in the three pages (grep for text outside `data-i18n-*` and `t(...)`). In the browser, pl and en show only their own language (screenshots in `screenshots-ui1/`).
- Acceptance 2 (same language rule or client sends language): both. Pages use `localStorage["interactive-doc-lang"]`, then `navigator.language`, then `en` (`_template/page-messages.js`, same rule as the doc page). Seed sections use the "client sends the language" option of PRD 4.5 / ADR 0054: the list page sends `pageLanguage()`.
- Acceptance 3 (every key in en and pl): `test_catalogs_have_equal_key_sets` and `test_every_key_used_by_a_server_rendered_page_is_in_the_english_catalog` pass. Only `pl` and `en` exist (ADR 0054 / PRD 4.5).
- Out of scope respected: API errors stay English (`data.error` is shown as-is; `POST /api/docs` error `invalid language` is English); `SKILL.md` unchanged.
- Test plan: "pl and en use the catalog" covered (backend catalog tests, 10 UI tests). "Missing key falls back to English" covered per key (`test_key_missing_in_a_language_falls_back_to_english`) and for unsupported language.
- Seed sections checked by direct call: `pl` gives Ogólne/Artefakty with Polish text; `en`, absent, `de` give English; `PL-pl` gives Polish; `language: 123` gives 400. Created in the browser in pl and en: sections General/Artifacts and Ogólne/Artefakty render in the doc page (`screenshots-ui1/seed-doc-pl.png`, `seed-doc-en.png`).
- Earlier i18n tasks (`i18n-catalog-mechanism`, `i18n-language-switcher`, `i18n-move-static-chrome-strings`): same key, same `pl-PL` to `pl` rule, `_template/doc.html` untouched (no template version bump). Consistent.
- Tests: `-p no:tach --ignore=tests/ui` 459 passed (outside the sandbox; inside it, 7 `test_token_usage` tests fail on socket bind, unrelated); `scripts` 116 passed; UI files listed in the request all pass; the known failure `test_long_single_word_slug_does_not_overflow_the_notice` fails the same way on a `git archive` of `upgrade` (1 failed, 5 passed there too). Not a blocker.

## Open questions of the implementer: judgement
1. No language switcher on list, archive, not-found: NOT blocking. ADR 0054 asks for a switcher in the UI (done by `i18n-language-switcher` on the doc page); the three pages read the same key, so the choice carries over. A first-time user whose browser is `en` cannot switch to pl before opening a thread. File a follow-up task (see should 1).
2. Seed titles stored in the creator's language: NOT blocking. Once written they are owner content (PRD 4.5 excludes free text); this is the stated cost of the "client sends the language" option. Add one sentence to ADR 0054 Consequences (should 2).
3. `Notatka wspólna` constant: NOT blocking. It is tied to the reserved section id and slug (`storage.SHARED_NOTE_SECTION_TITLE`, `notatka-wspolna`), and the seed screenshot shows Polish title in an English doc. It is a visible gap for English users; file a follow-up (should 3).

## Should
1. Follow-up task: language switcher (or link to set language) on list, archive and not-found pages.
2. ADR 0054: record that seed section titles stay in the creator's language.
3. Follow-up task: shared-note section title in the catalog without breaking the reserved id/slug (title is display only; id is the anchor).

## Nit
1. Page title (`<title data-i18n-text>`) and heading are empty until the script at the end of `<body>` runs; a very slow load shows an empty tab title. Acceptable.
