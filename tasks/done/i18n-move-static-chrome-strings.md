---
ui_principle: Consistency
adr: [adr/0054-full-i18n-message-catalog.md]
findings: []
severity: medium
---

# Move static chrome strings (headings, buttons, tooltips) to the catalog

## Problem
UI chrome mixes English and Polish literals in `_template/doc.html` (see `agents/ui-inventory.md`). Part 3 of 7 of the former `full-i18n`. Source: product owner decision of 2026-12-06 (`agents/prd.md` 4.5). Languages: `pl` and `en` only (ADR 0054).

## Acceptance criteria
- [x] Every static string (headings, buttons, labels, tooltips, `title` and `aria-label` text) in `_template/doc.html` uses `t(key)`.
- [x] Every key exists in the English catalog first, then in the Polish catalog.
- [x] `agents/ui-inventory.md` lists the keys or points to the catalog.

## Test plan
- UI: switch to Polish; check chrome and tooltips at 375 and 1440 px.
- Static test: the key sets of `en` and `pl` are equal (the full guard is in `i18n-guard-tests`).

## Notes
- Depends on `i18n-catalog-mechanism` and `i18n-language-switcher`.
- Split from the former `full-i18n` task.

## Implementation
- What: `_template/doc.html` v91 (was v84 on the branch before the merge of upgrade). About 120 static strings moved to the en and pl catalogs. Markup uses `data-i18n-*` attributes, bound by `applyStaticChrome()`. Script strings use `t(key)`. `setUiLanguage` re-applies chrome, contents toggle, offline banner, tasks widget and the sections. `agents/ui-inventory.md` lists the key groups.
- Tests: `tests/test_0054_catalog_keys.py` (en and pl key sets equal, used keys exist, catalog keys used). `tests/ui/test_0054_static_chrome_strings.py` (11 tests: Polish chrome and tooltips at 375, 768 and 1440 px, switch without reload, draft kept). Backend: 373 passed. Related UI files pass. Screenshots: `tasks/review/i18n-move-static-chrome-strings/screenshots/`.
- Limits: dynamic strings stay for `i18n-move-dynamic-strings`. The metrics sparkline tooltip keeps its language until the next metrics poll.

### Rework 1 (UI review 1)
- What: the offline banner (`offline.*`, with plural forms), the tasks widget summary and status labels (`tasks.summary`, `tasks.status.*`) and the `#status` line (`status.*`, kept in `statusMessage` and redrawn by `showStatus()`) come from the catalog and are re-applied in `setUiLanguage`. The attach-image label carries `data-i18n-title`, so a switch refreshes it. Template version stayed v84 (now v91).
- Tests: `tests/test_0054_catalog_keys.py` allows only `language.name.en` and `language.name.pl` as unused keys, reads `labelKey`, `key`, `showStatus` and `UNSENT_NOTE_KEY` as key use, and checks the new keys in both catalogs. `tests/ui/test_0054_static_chrome_strings.py` adds 5 tests: pl banner and switch to en, pl plural forms, tasks widget pl and en, attach-image titles after a switch, `#status` after a switch. Backend: 374 passed. UI files run one at a time: static chrome (16), language switcher, message catalog, sensitive mode, persist drafts, toolbar touch targets, history trimmed note, offline outbox: all pass.

## Review
Round 1: feature APPROVED, code APPROVED, UI CHANGES REQUESTED (offline banner, tasks widget, runtime label refresh, `#status` in English under `pl`). The implementer fixed these in Rework 1.
Round 2: feature, code and UI all APPROVED. Reports in `tasks/done/i18n-move-static-chrome-strings/reviews/`; screenshots in `screenshots/` (implementer), `screenshots-ui/` (UI round 1) and `screenshots-ui-2/` (UI round 2).
Merge: `upgrade` was merged into the branch. Conflicts: the `_template/doc.html` version header and changelog, the search input, the collapse-controls toolbar, the `+tag` button, and one block in `agents/ui-inventory.md`. All were resolved by keeping both sides: the catalog attributes and `tHtml()` from this branch, the new touch-target, contrast and wide-content classes from `upgrade`. Template version is v91 (upgrade was at v90); the version mentions in `agents/ui-inventory.md` were renumbered. No new English literal chrome came in from `upgrade`.
Non-blocking follow-ups:
- The `Changes from Version N to Current` heading (about lines 2079 and 2220), `Search failed.`, `zapisywanie…` and `connecting…`-style literals: added to the scope of `i18n-move-dynamic-strings`.
- `metrics.cache_title` keeps the old language until the next metrics poll (documented).
- The tasks UI test renders only 2 of the 4 statuses. Follow-up: `cover-all-task-statuses-in-i18n-ui-test`.
- The shared-note section title "Notatka wspólna" is a backend constant `SHARED_NOTE_SECTION_TITLE` (`storage.py:740`) and shows in Polish when the UI is `en`. Follow-up: `localize-shared-note-section-title`.
- The longer "Do przeglądu" badge truncates task names sooner.
- Touch targets at exactly 768 px: non-blocking per the orchestrator, owner decision pending. The UI report is not an approval for that point.
