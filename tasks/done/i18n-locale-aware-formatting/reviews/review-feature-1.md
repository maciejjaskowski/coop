# Feature review 1: i18n-locale-aware-formatting (commit 25068a7)

Verdict: APPROVED

Checked in a real browser (hub fixture, seeded comments, forced metrics payload):
- `formatNumber` uses `Intl.NumberFormat(catalogLanguage())`. English: "1.5s/850ms", "1,234,567tok". Polish: "1,5 s/850 ms", "1 234 567 tok." (U+00A0 groups, confirmed by the UI test).
- Comment time: en "yesterday 15:32", "Mar 1 15:32"; pl "wczoraj 15:32", "1 mar 15:32".
- Age: en "2h05", pl "2 godz. 05 min".
- Language switch redraws comment time and token count with no reload (UI test 6 passed; marker kept).
- Browser language `de-DE` falls back to English (UI test 7 passed).
- Acceptance criteria met. No `toLocaleString`, `toFixed`, `padStart` left in the template code.

Findings (non-blocking):
1. `datumKey()` (doc.html ~3790) and the actions key (~4306) still fold in `uiLanguage()`, not `catalogLanguage()`. Result is the same for supported languages; for `de-DE` a switch cannot happen without a stored key, so no visible bug. Low.
2. Template version v108 may clash with other tasks; the merge agent renumbers.
3. `tests/ui/test_0017_sent_comment_rendering.py` has no `ui` marker, so `-m ui` deselects all 3 tests ("3 deselected", no result). Run without `-m ui`: 3 passed. Pre-existing, not from this task. Suggest a follow-up task.
