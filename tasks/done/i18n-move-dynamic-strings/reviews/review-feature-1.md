# Feature review 1: i18n-move-dynamic-strings (commit 36580d0)

Verdict: APPROVED

## Checked
- Acceptance criteria 1-3 and all five "added scope" items are met. 177 en keys and 177 pl keys, same set (key parity test and a manual diff).
- Polish plurals via `new Intl.PluralRules(entry.language)` in `t()`. pl `time.days_ago`, `time.age_days`, `metrics.errors_title` have one/few/many/other. Browser test for 0, 1, 2, 5, 22: 0 many, 1 one, 2 few, 5 many, 22 few (`błędów`, `błąd`, `błędy`, `błędów`, `błędy`). Correct.
- `metrics.cache_title` follows a language switch: `setUiLanguage` redraws metrics and sparkline from `lastMetrics` / `lastSparklinePoints`. Mutation test confirms the UI test fails without it.
- `#status` starts from `status.connecting`; saving tag, search failed, history heading, shared note labels, column letters, agent states, send status, discussion/implementation labels, attach errors, resolve failure: all through `t()`.
- Tests: backend 402 passed, 7 failed (all `test_token_usage`, sandbox EPERM, expected). `test_0054_no_dynamic_literals.py` and `test_0054_catalog_keys.py` pass. `tests/ui/test_0054_dynamic_strings.py`: 15 passed.
- `git show --stat` holds all claimed files (template, 4 docs, task file moved todo to review, 6 screenshots, 3 test files). `git status` is clean.

## Open item: test_0051_server_generated_ids_in_handlers.py
Not caused by the task. On a `git archive` of aa5c60a (parent of the task) and of 36580d0 the same test fails the same way: `test_hostile_pending_id_copies_and_retries_without_running_script`, `wait_for_selector("[data-send-status=sent]")` times out at line 132. 2 pass, 1 fail in both runs. (The selector differs from the one the implementer named, but the result is identical on base and task.) Treat as environment/pre-existing; file a follow-up.

## Mutation checks (archive copy)
- Remove a pl key: `test_catalogs_have_equal_key_sets` fails. Caught.
- Drop pl `few` in `time.days_ago`: plural-category test fails. Caught.
- Reinsert `Search failed.` literal: both static tests fail. Caught.
- Remove metrics/sparkline redraw on switch: UI cache-title test fails. Caught.
- Hard-code `PluralRules("en")`: only the `metrics.errors_title` UI test fails. Caught, but see N1.
- `tMarkup` without `escapeHtml`: ALL tests pass. Not caught, see code review B1.

## Non-blocking
1. N1. `POLISH_DAYS_AGO` expected strings use "dni" for 0, 2, 5, 22, so the `days_ago` test cannot tell few/many/other apart. Only `metrics.errors_title` guards the plural rule. Add a pl case where forms differ, or assert `few` vs `many` separately.
2. N2. `PLURAL_KEYS` in `test_0054_no_dynamic_literals.py` omits `time.age_days`, a pl plural key.
3. N3. Toast-like errors from server text (`data.error`) stay untranslated. This is documented in the task limits; fine.
