---
ui_principle: Documentation
adr: []
findings: []
severity: low
priority: P2
---

# Assert single charset meta and catch 1440 in i18n format scan

## Problem
The i18n format scan in `tests/test_0054_locale_aware_formatting.py` cuts the template at the last `<meta charset="UTF-8">` with `rsplit`. If the tag recurs, the scanned code shrinks silently. The `BARE_MINUTES_PER_DAY` regex finds `24 * 60` but not `1440`.

## Evidence
- Review of harden-i18n-format-scan-tests, non-blocking notes.

## Acceptance criteria
- [ ] The test asserts that `<meta charset="UTF-8">` occurs exactly once in `_template/doc.html`.
- [ ] `BARE_MINUTES_PER_DAY` also finds a bare `1440`.

## Test plan
- Mutate each case once and see the test fail. Run `tests/test_0054_locale_aware_formatting.py`.

## Implementation
Changed `tests/test_0054_locale_aware_formatting.py`:
- New `test_the_template_has_a_single_header_end_marker_adr_0054` asserts `<meta charset="UTF-8">` occurs exactly once in `_template/doc.html`.
- `BARE_MINUTES_PER_DAY` now also matches a bare `1440` (word boundaries).

Tests run: the file, 6 passed. Mutation checks, each twice, in a temporary copy: a second meta tag makes the new test fail (and two scan tests); `const MINUTES = 1440;` in the template makes the bare-minutes test fail.

Open questions: none. Known limitations: none.

## Review
- Feature review: round 1 APPROVED. Code review: round 1 APPROVED. UI review: N/A (tests only).
- Outcome: merged with batch test-tidy-2. Reports in `tasks/done/test-tidy-2/reviews/`.
