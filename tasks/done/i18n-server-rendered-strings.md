---
ui_principle: Consistency
adr: [adr/0054-full-i18n-message-catalog.md]
findings: []
severity: medium
---

# Server-rendered strings through the catalog

## Problem
The server renders text (for example the doc list and error pages) with literals. Part 5 of 7 of the former `full-i18n`. Source: product owner decision of 2026-12-06 (`agents/prd.md` 4.5). Languages: `pl` and `en` only (ADR 0054).

## Acceptance criteria
- [ ] Every user-visible string that the server renders uses the message catalog (ADR 0054).
- [ ] The server uses the same language resolution as the UI, or receives the language from the client (as ADR 0054 decides).
- [ ] Every key exists in the English and the Polish catalog.
- [ ] Not in scope: free text that the owner or the agent writes; `SKILL.md` and the API.

## Test plan
- Backend: server-rendered text in Polish and English uses the catalog.
- Backend: a missing key falls back to English.

## Notes
- Depends on `i18n-catalog-mechanism`.
- Split from the former `full-i18n` task.

## Implementation
What changed:
- Catalog files `_template/messages/en.json` and `pl.json` (English is the base) hold every text of the list page (`index.html`), the archive page (`archive.html`), the not-found page (`_template/not-found.html`) and the starter sections of a new doc (`seed.*`).
- `src/interactive_docs/messages.py` loads the catalogs, resolves a language tag (`pl-PL` gives `pl`), falls back to English per key, and inlines the catalogs into a page at `{{MESSAGE_CATALOGS}}` (`</` is escaped for the script tag). Registered in `tach.toml`; `routes_docs.py` depends on it.
- `_template/page-messages.js` (served from `/_template/`): the same language rule as the doc page (`localStorage["interactive-doc-lang"]`, then `navigator.language`, then English), `t()`, and `applyPageMessages()` for `data-i18n-text`, `data-i18n-title`, `data-i18n-placeholder`. It also sets `<html lang>`.
- The three pages use `t()` and `data-i18n-*` instead of literals (labels, tooltips, prompts, tag and work-status labels, silent-agent text, the shortened-address notice). The "No group" sentinel now compares with the catalog text.
- Decision of ADR 0054 "client sends the language": `POST /api/docs` takes an optional `language`; the list page sends `pageLanguage()`. The server then seeds the General and Artifacts section titles and texts from the catalog (English when absent or unsupported). `agents/coop-api.md`, `agents/ui-inventory.md`, `agents/architecture.md` and `CONTEXT.md` are in sync.
- `_template/doc.html` is not changed, so no template version bump (independent of `i18n-move-dynamic-strings`).
- `tests/test_style_404_page_for_unknown_doc_slug.py`: the "no reflected slug" check now looks for the hostile payload, because the page has an inline script now.

Tests run:
- `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`: 459 passed.
- `.venv/bin/python -m pytest -q scripts`: 116 passed.
- `tach check`, `ty check src scripts`, `scripts/check_no_cross_module_private_use.py`: clean.
- New backend tests `tests/test_0054_server_rendered_catalog.py`: equal key sets, used keys exist, catalogs inlined in all three pages, pl and en text, region tag, per-key fallback to English, unknown language, unknown key, seed sections in pl, en and absent language.
- New UI tests `tests/ui/test_0054_server_rendered_pages.py` (10 passed): list, not-found and archive pages in pl and en, Polish seed sections after creating a thread in the form, no sideways scroll at 1440/768/375.
- Existing UI files, one at a time: `test_0049_agent_liveness`, `test_0051_slug_in_doc_list_frame_src`, `test_0051_titles_in_doc_list_and_archive`, `test_0051_group_and_agent_id_in_doc_list`, `test_landing_page_phone_width`, `test_style_404_page_for_unknown_doc_slug`, `test_favicon`: all pass. `test_tell_user_when_slug_was_shortened::test_long_single_word_slug_does_not_overflow_the_notice` fails, and it fails the same way on `upgrade` (before this change): the phone layout collapses the list pane after creation, so the notice is hidden.
- Screenshots: `tasks/review/i18n-server-rendered-strings/screenshots/` (list, archive, not-found in pl and en at 1280 px).

Open questions:
- The list, archive and not-found pages have no language switcher. The language is set on a doc page (same `localStorage` key). Should the list page get a switcher?
- Seed section titles are stored in the language of the creator and do not change when the language changes later (they are content once written).
- Text from the API (`data.error`, JSON errors) stays English (out of scope per the task and ADR).

Known limitations:
- The shared-note title `Notatka wspólna` is a reserved constant tied to its section id and slug, so it is not in the catalog.
- The pages redraw the list with the new language on the next 3 s poll; static chrome is applied on load.

### Rework round 1
- Escaping: `render_catalogs_into` now escapes every `<` as `\u003c`; `load_catalogs` is cached (`functools.cache`); the module docstring of `messages.py` is gone.
- New tests: `test_hostile_catalog_value_stays_data_in_the_rendered_page` (3 values: `</script><img src=x onerror=alert(1)>`, `<!--<script>`, `</SCRIPT >`) and a UI test that the hostile heading renders as text with no `img`. The 404 test also checks the escaped slug is absent.
- Mutation on a `git archive` copy (escaping removed, confirmed with grep): `tests/test_0054_server_rendered_catalog.py` gives 3 failed (the hostile-value tests), e.g. `assert 4 == 6` on the count of `<script` against `</script>` tags.
- "No group" sentinel is now a `data-ungrouped` attribute; `createDoc` builds one body; ADR 0054 gets one sentence on seed titles (status unchanged).

## Review
- Rounds: 3 (feature 1, UI 1, code 3). Final verdicts: feature APPROVED r1 (b935c11), UI APPROVED r1 (b935c11), code APPROVED r3 (8ea069d).
- Round 1: code CHANGES REQUESTED (MUST: no test for the `</` escaping of the inlined catalog; SHOULD: narrow escaping, catalogs loaded twice per `translate`, `{{SENSITIVE_MODE}}` order). Feature and UI APPROVED.
- Round 2: code CHANGES REQUESTED. The report `review-code-2.md` is missing from the review directory. Per review-code-3, the round 2 MUST was a catalog-cache test-isolation problem: tests shared the cached `messages.load_catalogs()` dict, so a test that changed it polluted the others.
- Round 3: code APPROVED on 8ea069d. The fix is an autouse fixture `fresh_catalog_cache` (`messages.load_catalogs.cache_clear()` before and after each test) and a `copy.deepcopy` of the catalogs in `test_key_missing_in_a_language_falls_back_to_english`. Mutation check: with the fix reverted, 2 of 3 tests fail.
- Outcome: approved. No template change (`_template/doc.html` untouched). At merge, `archive.html` and `index.html` combine this task's catalog scripts and `data-i18n-*` with the prefix-aware `PATH_PREFIX` work (`page-messages.js` is now loaded through `document.write` with the prefix, `data-route` on links, the `/api/docs` fetch uses `PATH_PREFIX`), and `routes_docs.py` and `tach.toml` keep both `hand_over` and `messages`.
- Accepted limits, filed as follow-ups: no language switcher on the list, archive and not-found pages; 16 px touch targets and slate-400 contrast (2.45 to 2.56:1) on list and archive (pre-existing); "Notatka wspólna" is already tracked by localize-shared-note-section-title. The failing test `test_long_single_word_slug_does_not_overflow_the_notice` was reported as pre-existing on `upgrade`.
- Reports in `tasks/done/i18n-server-rendered-strings/reviews/`, screenshots in `tasks/done/i18n-server-rendered-strings/`.
