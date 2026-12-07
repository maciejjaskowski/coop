# Feature review 1: harden-i18n-format-scan-tests (commit 96909db)

Verdict: APPROVED

Checked against the task items and the three carried findings (2, 3, 4) of i18n-locale-aware-formatting reviews 1 and 2.

1. NumberFormat locale scan: DELIVERED. New test `test_every_number_format_gets_the_catalog_language_adr_0054` requires each `Intl.NumberFormat(` call to start with `catalogLanguage()`. It asserts at least one call. The docstring also names the UI tests for hand-made digit grouping. Mutant `Intl.NumberFormat("en", ...)` fails the test (2 of 2 runs).
2. Header-end split: DELIVERED. The split is now the last `<meta charset="UTF-8">` (single occurrence, line 798). A `-->` inside the header keeps all 5 tests green (2 of 2). A new test checks the header marker is excluded.
3. MINUTES_PER_DAY: DELIVERED. `MINUTES_PER_DAY = MINUTES_PER_HOUR * HOURS_PER_DAY` replaces both bare `24 * 60`. Template bumped to v112 with header history; `agents/ui-inventory.md` updated. Behaviour is unchanged. Restoring `24 * 60` fails the new test (2 of 2).
4. Docstring: DELIVERED.

Findings:
1. (Info) The remaining gap (hand-made digit grouping) is only caught by UI tests. The docstring states this, as the task allows.
2. (Info) v112 may collide with branch task/make-old-marked-del-fallback-keep-single-tilde, which also uses v112. Non-blocking; the merge agent renumbers.
