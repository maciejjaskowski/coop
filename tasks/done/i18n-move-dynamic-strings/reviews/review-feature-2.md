# Feature review 2: i18n-move-dynamic-strings (commit d4b6993)

Verdict: APPROVED

## Checked
- Round 1 was APPROVED. The rework adds safety tests, two small UI fixes from `review-ui-1.md`, and test hygiene. No acceptance criterion is weakened.
- UI fixes: the search-failed line has `data-i18n-text="search.failed"`; new test `test_failed_search_message_follows_a_language_switch_adr_0054` (pl to en shows "Search failed."). "Previous versions (N)" uses `history.previous_versions` (pl "Poprzednie wersje (N)"), tested. Both pass.
- Round 1 acceptance still met: dynamic status, error, toast and count texts use `t()`; Polish plurals through `Intl.PluralRules`; en and pl key sets equal (key parity test passes).
- UI file `tests/ui/test_0054_dynamic_strings.py`: 22 passed. The rework did not change layout; no new screenshots needed.
- Backend: 440 passed, 7 failed (`tests/test_token_usage.py`); scripts 110 passed, 1 failed. All 8 failures are `PermissionError: Operation not permitted` on a local socket in my sandbox, not related to this task.
- Mutation check: removing `escapeHtml` from `tMarkup` now fails 3 tests (round 1: 0).

## Non-blocking
1. Follow-ups named in the task (inflection "od Wersja 1", touch targets, contrast) must be filed in `tasks/todo`; I did not verify they are.
2. Server error text (`data.error`) stays untranslated; documented limit.
