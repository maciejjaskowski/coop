---
ui_principle: Consistency
adr: [adr/0054-full-i18n-message-catalog.md]
findings: []
severity: medium
---

# Move dynamic strings (status labels, errors, toasts, counts with plurals) to the catalog

## Problem
Strings that the code builds at run time (status labels, errors, toasts, counts) are literals. Part 4 of 7 of the former `full-i18n`. Source: product owner decision of 2026-12-06 (`agents/prd.md` 4.5). Languages: `pl` and `en` only (ADR 0054).

## Acceptance criteria
- [x] Every status label, error, toast and count text uses `t(key)` with parameters.
- [x] Counts use `Intl.PluralRules` (Polish: one/few/many/other).
- [x] Every key exists in the English and the Polish catalog.

## Test plan
- UI: trigger each status, error and toast in Polish and English.
- UI: counts of 0, 1, 2, 5, 22 in Polish show the correct plural form.

## Notes
- Depends on `i18n-catalog-mechanism`. Can run in parallel with `i18n-move-static-chrome-strings`.
- Split from the former `full-i18n` task.

## Added scope (from review of i18n-move-static-chrome-strings, non-blocking)
- [x] The `Changes from Version N to Current` heading in `_template/doc.html` (about lines 2079 and 2220).
- [x] `Search failed.`
- [x] `zapisywanie…` (saving indicator).
- [x] `connecting…`-style literals (initial `#status` text and similar).
- [x] `metrics.cache_title` refreshes on a language switch (decision: yes; setUiLanguage redraws the cached metrics and sparkline).

## Implementation
- `_template/doc.html` (template version 103 after merging upgrade; renumbered from 101 when upgrade reached v102): about 60 new keys in the en and pl catalogs (`send_status.*`, `agent_state.*`, `agent.silent*`, `history.*`, `time.*`, `search.failed`, `tag.saving`, `discussion.*`, `implementation.*`, `resolve.save_failed`, `metrics.*`, `attach.*`, `shared_note.*`, `column.width_short_*`). Status tables use `labelKey`. Plural keys (`time.days_ago`, `time.age_days`, `metrics.errors_title`) have one/few/many/other in pl. New helper `tMarkup(key, htmlParams)` escapes catalog text and then inserts caller-escaped HTML. `#status` starts as `status.connecting`. Cached metrics and sparkline redraw on a language switch.
- Tests: `tests/test_0054_no_dynamic_literals.py` (removed literals gone, pl plural categories complete), `tests/ui/test_0054_dynamic_strings.py` (15 browser tests: plurals 0/1/2/5/22, status badges, agent states, search and resolve failures, send status, history headings, saving tag, attach errors, cache title refresh). `tests/test_0054_catalog_keys.py` also reads `tMarkup`.
- Screenshots: `tasks/review/i18n-move-dynamic-strings/screenshots/{en,pl}-{375,768,1440}.png`.
- Docs: `agents/ui-inventory.md`, `agents/prd.md` 4.5, `agents/dev-practices.md`, `CONTEXT.md`.
- Limits: server error text (`data.error`) and console messages stay untranslated. `SHARED_NOTE_SECTION_TITLE` is a follow-up. Index and archive pages not changed. `tests/ui/test_0051_server_generated_ids_in_handlers.py` timed out in one sweep run; the same file does not finish in 200 s on the baseline checkout either, so it is likely an environment issue.

### Rework round 1
- Merged `upgrade`; conflicts in `_template/doc.html` (header and history block: this task is now v101; `RESOLVE_SAVE_FAILED_SUFFIX` stays removed; upstream `toc-chip` class kept on the status chips) and `tests/test_0054_catalog_keys.py` (upstream key shape plus `tMarkup`).
- Code B1: UI tests for `tMarkup` with HTML in the catalog text, `$&`/`$1`, `{to}` inside an HTML param, hostile author in a search result (`history.by_author`) and hostile section title in the Resolve failure message. The old Resolve test is renamed `test_failed_resolve_message_is_polish_adr_0054`. Mutation check: `tMarkup` without `escapeHtml` fails the three `tmarkup` tests.
- N1: `POLISH_DAYS_AGO` renamed `POLISH_DAYS_AGO_SAME_FORM_AFTER_ONE` (the few/many/other forms are equal; `metrics.errors_title` guards the plural rule). N2: `time.age_days` added to `PLURAL_KEYS`. N3: `code_after_catalogs()` is now `code_outside_catalogs()` with named parts.
- UI review: the search-failed line has `data-i18n-text`, so a language switch relabels it; "Previous versions (N)" uses the new key `history.previous_versions` (pl "Poprzednie wersje (N)"). Not fixed (follow-ups): "od Wersja 1" inflection, touch targets, contrast.
- Tests: `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui` 447 passed; `scripts` 111 passed; `tests/ui/test_0054_dynamic_strings.py` 22 passed.

### Merge
- Merged `upgrade` again (template v102 on upgrade); this task is now template v103. Conflicts in `CONTEXT.md` and `_template/doc.html` (history block, send-status code). The stale-limit change (remove-sent-stale-time-limit) wins: no stale state, no `send_status.stale|retry|discard` keys; `send_status.waiting` is "sent, waiting for the agent to read it" (pl unchanged), amber-800.
- Fix at merge: `#status` lost `data-i18n-text="status.connecting"`; `applyStaticChrome()` at the end of `render()` reset the status line to "connecting…" after a language switch. `showStatus()` owns the text now (`test_status_line_follows_the_language` passes).
- Tests at merge: backend 450 passed; `scripts` 132 passed; `scripts/bridges` 96 passed; UI `test_0054_dynamic_strings.py` 22 passed, `test_0054_static_chrome_strings.py` 16 passed, `test_0017_sent_comment_has_no_time_limit.py` 6 passed.

## Review
Screenshots: `tasks/done/i18n-move-dynamic-strings/*.png` (implementer) and `.../ui/` (UI reviewer). Reports: `tasks/done/i18n-move-dynamic-strings/reviews/`.

### Round 1 (commit 36580d0)
- Feature: APPROVED. All criteria met; 177 en and 177 pl keys; plurals 0/1/2/5/22 correct.
- UI: APPROVED (en and pl at 375/768/1440). Non-blocking: search-failed line not relabelled on a switch (fixed in rework); "Previous versions (N)" untranslated (fixed in rework); "od Wersja 1" inflection, retry/copy touch targets, "Metrics" heading contrast 2.56:1, "Notatka wspólna" Polish in en, history checkboxes 13x13, `tmarkup` helper name (follow-ups).
- Code: CHANGES REQUESTED. B1: `tMarkup` escaping had no test (removing `escapeHtml` failed nothing). N1 to N3: test naming and constants.

### Round 2 (commit d4b6993)
- Code: APPROVED. B1 fixed by five hostile-input UI tests; mutation check fails 3 tests without `escapeHtml`.
- Feature: APPROVED. Non-blocking: file the follow-ups; server `data.error` stays untranslated (documented).
- UI: APPROVED in round 1; the rework changed no layout.

### Outcome
Merged. Known unrelated: `tests/ui/test_0051_server_generated_ids_in_handlers.py` fails the same on the base (separate follow-up).
