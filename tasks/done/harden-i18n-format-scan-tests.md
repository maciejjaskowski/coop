---
ui_principle: Consistency
adr: [adr/0054-full-i18n-message-catalog.md]
findings: []
severity: low
---

# Harden the scan tests of locale-aware formatting

## Problem
`tests/test_0054_locale_aware_formatting.py` has three known gaps:
- The deny-list test does not catch hand-made digit grouping or `Intl.NumberFormat("en", ...)`. UI tests cover this, but the test docstring does not say so.
- `HEADER_END = "-->"` splits the template at the first `-->`. It breaks if the version header ever contains `-->` earlier.
- `relativeTimeLabel` uses a bare `24 * 60` next to named constants (`HOURS_PER_DAY` exists).

## Evidence
- Code review 1 and 2 of i18n-locale-aware-formatting, findings 2, 3 and 4 (`tasks/done/i18n-locale-aware-formatting/reviews/`).

## Acceptance criteria
- [ ] The scan test fails when `Intl.NumberFormat(` is not followed by `catalogLanguage()`, or its docstring names the UI tests that cover the gap.
- [ ] The header end is found in a way that survives an earlier `-->`.
- [ ] `relativeTimeLabel` uses named constants. If this changes `_template/doc.html`, bump the template version.

## Test plan
- Mutate each case once and see the test fail. Run `tests/test_0054_locale_aware_formatting.py` and `tests/test_template_version_tagging.py`.

## Implementation
What changed:
- `_template/doc.html` v112: new `MINUTES_PER_DAY = MINUTES_PER_HOUR * HOURS_PER_DAY`; `relativeTimeLabel` uses it in both places. Header and history entry updated. `agents/ui-inventory.md` names the constant and v112. The behaviour is unchanged.
- `tests/test_0054_locale_aware_formatting.py`: the docstring names the UI tests that cover hand-made digit grouping; new test requires every `Intl.NumberFormat(` to start with `catalogLanguage()`; the header end is now `<meta charset="UTF-8">` (last occurrence), so an earlier `-->` does not matter; new tests check the header is excluded and no bare `24 * 60` stays.

Tests: full non-UI suite 546 passed; scripts 151; scripts/bridges 112; tach check OK; tests/ui/test_0054_locale_aware_formatting.py 7 passed. Mutations on a git archive copy, each twice: `Intl.NumberFormat("en", ...)` fails; restored `24 * 60` fails; `-->` inside the header keeps the test green (and the old first-`-->` split fails 4 tests on the same input).

Open questions: none.
Limits: hand-made digit grouping is still found only by the UI tests.

## Review
- Rounds: 1 (feature and code on commit 96909db; UI not applicable, no behaviour change).
- Findings: none blocking. Non-blocking: `rsplit` on the last `<meta charset="UTF-8">` silently shrinks the scanned code if the tag recurs; `BARE_MINUTES_PER_DAY` regex misses `1440`. Filed as a follow-up todo.
- Outcome: APPROVED by feature and code reviewers. Template v112 confirmed as upgrade max (v111) + 1. Reports in `tasks/done/harden-i18n-format-scan-tests/reviews/`.
