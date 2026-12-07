---
ui_principle: Consistency
adr: [adr/0054-full-i18n-message-catalog.md]
findings: []
severity: low
---

# Locale-aware time and number formatting

## Problem
Only the comment time uses the language today (`formatCommentTime()`). Part 6 of 7 of the former `full-i18n`. Source: product owner decision of 2026-12-06 (`agents/prd.md` 4.5). Languages: `pl` and `en` only (ADR 0054).

## Acceptance criteria
- [x] `formatCommentTime()` and all other time and number formats use `Intl` with the active language.
- [x] A language change updates the formats without a reload.

## Test plan
- UI: switch to Polish; check comment time and numbers; switch to English and check again.

## Notes
- Depends on `i18n-catalog-mechanism` and `i18n-language-switcher`.
- Split from the former `full-i18n` task.

## Implementation
- `_template/doc.html` (template v111): new `formatNumber(value, options)` uses `Intl.NumberFormat` with `catalogLanguage()`. It replaces `toLocaleString()` (token counts, cache rate), `toFixed(1)` (latency seconds: "1,5 s" in Polish) and `padStart` (age minutes: "1 godz. 05 min"). `formatCommentTime()` callers pass `catalogLanguage()` instead of `uiLanguage()`, so a browser language outside `pl` and `en` (for example `de-DE`) formats in English, like the catalog. New named constants `MS_PER_SECOND`, `MINUTES_DISPLAY_DIGITS`, `LATENCY_SECONDS_FRACTION_DIGITS`.
- A language switch already redraws through `datumKey()` and `renderTocMetrics`; the new UI test proves the comment time and token count change without a reload.
- Tests: `tests/test_0054_locale_aware_formatting.py` (no locale-blind calls remain), `tests/ui/test_0054_locale_aware_formatting.py` (7 browser tests). `test_0054_language_switcher.py` sample now uses `catalogLanguage()`.
- Mutation check on a copy outside the worktree: `Intl.NumberFormat("en")` and a hard-coded `"en"` comment locale fail 4 of 7 UI tests. Rework round 1: the scan test now parses every `formatCommentTime(` call with balanced parentheses (2 calls: the bubble and `timeHtml`) and asserts each has `catalogLanguage()` and none has `uiLanguage()`. Mutation check on a copy under a unique `$TMPDIR` dir, run from the copy root, each mutant twice: (a) `uiLanguage()` in `timeHtml`, (b) `uiLanguage()` in the bubble call, (c) `toLocaleString()` back in `formatTokens`; all three fail the scan tests both times (1 failed, 1 passed); unmutated copy 2 passed. `datumKey()` and the actions key now use `catalogLanguage()` (no visible effect).
- Docs: `agents/ui-inventory.md`, `agents/architecture.md` (ADR 0054 line).
- Tests run: backend 503 passed; `scripts` 138 passed; `scripts/bridges` 102 passed; UI `test_0054_locale_aware_formatting.py` 7, `test_0054_dynamic_strings.py` 22, `test_0054_static_chrome_strings.py` 16, `test_0054_language_switcher.py` 14 passed.
- Screenshots: `tasks/review/i18n-locale-aware-formatting/screenshots/{en,pl}-{1440,375}.png` show the metrics line ("1,5 s/850 ms · 1 234 567 tok." in Polish). They show no comment bubble (the seeded section did not render in the screenshot script); comment time is covered by the UI tests.
- Limits: `{count}` in plural keys (`time.days_ago`) stays a plain integer, because it also selects the plural form.

## Review

Rounds: 2. Reports in `tasks/done/i18n-locale-aware-formatting/reviews/`, screenshots in `tasks/done/i18n-locale-aware-formatting/screenshots/` (implementer) and `screenshots-ui1/` (UI reviewer, four widths, en and pl).

Round 1 (commit 25068a7):
- Feature: APPROVED. Non-blocking: `datumKey()` and the actions key used `uiLanguage()`; template version may clash; `tests/ui/test_0017_sent_comment_rendering.py` has no `ui` marker (pre-existing).
- UI: APPROVED at 1440/1280/768/375. No overflow, no console errors.
- Code: CHANGES REQUESTED. Blocking: the scan-test regex `formatCommentTime\([^)]*uiLanguage\(\)` could never match (`[^)]*` stops at the `)` of `new Date()`), so the test passed for the wrong reason. Low: deny-list test misses hand-made grouping and `Intl.NumberFormat("en")`; `HEADER_END = "-->"` fragile; pre-existing `24 * 60`.

Round 2 (commit ff159df): scan test rewritten with balanced-parenthesis call extraction (exactly 2 calls, each with `catalogLanguage()`); `datumKey` and `actionsKey` use `catalogLanguage()`. Six mutations killed. Feature APPROVED, UI APPROVED, Code APPROVED.

Outcome: merged. Template renumbered v108 to v111 on merge with `upgrade` (v110). The stray `-->` after the v109 and v110 history entries was removed so the header comment stays closed once. Follow-up: `harden-i18n-format-scan-tests`.
