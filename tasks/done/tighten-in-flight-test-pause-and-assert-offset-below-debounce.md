---
ui_principle: Consistency
adr: []
findings: []
severity: low
priority: P2
---

# Tighten the clock pause in the in-flight persist-drafts test

## Problem
The clock pause constant in `tests/ui/test_0017_persist_drafts.py` is not load-bearing: the in-flight test does not fail without it. The offset is not asserted to stay below the debounce time.

## Evidence
Review of `name-clock-pause-offset-in-persist-drafts-test` (batch 14, Review section in `tasks/done/`).

## Acceptance criteria
- [ ] The in-flight test fails when the pause is removed (mutation check).
- [ ] A check asserts that the pause offset is below the debounce time.

## Test plan
- The affected UI test file passes when run alone, 5 times in a row.

## Notes
- Non-blocking follow-up from the batch 14 reviews.

## Implementation
- Test file: `tests/ui/test_0017_persist_drafts.py` only.
- In-flight test: after the second fill it waits `DEBOUNCE_ELAPSED_WAIT_MS` (debounce + 200 ms real time) and asserts the stored draft does not yet hold the extra text. Without the clock pause the debounce fires in that wait and the assertion fails, so the pause is now load-bearing.
- New test `test_clock_pause_offset_stays_below_the_debounce_time` asserts `0 < offset < save_debounce_ms`.
- Tests run: file passed 5 times in a row (17 passed each). Mutation on a `git archive`-like copy: removing `page.clock.pause_at` fails the in-flight test (2/2 runs); changing `// 2` to `* 2` fails the offset test (2/2 runs).
- Limits: the in-flight test now takes about 0.3 s longer (debounce wait). It is a UI test, so the 0.1 s budget does not apply to it.

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (test only). No findings; no rework. Batch `ui-test-hardening` (four tasks, one branch). The reviewer reports were not found on disk at merge time, so `tasks/done/ui-test-hardening/reviews/` holds no report files.
Merge: `upgrade` merged into the branch with no conflicts. No template change, so no version renumber.
