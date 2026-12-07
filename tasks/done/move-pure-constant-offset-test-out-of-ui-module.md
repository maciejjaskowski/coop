---
ui_principle: Consistency
adr: []
findings: []
severity: low
priority: P2
---

# Move the pure-constant offset test out of the UI-marked module

## Problem
`test_clock_pause_offset_stays_below_the_debounce_time` in `tests/ui/test_0017_persist_drafts.py` checks only constants (`0 < offset < save_debounce_ms`). It needs no browser, but the module is UI-marked, so it runs only in the slow UI run.

## Evidence
- Code review of tighten-in-flight-test-pause-and-assert-offset-below-debounce (non-blocking).

## Acceptance criteria
- [ ] The offset test lives in a non-UI test module and runs in the default fast run.
- [ ] It still fails when `// 2` is changed to `* 2` in the offset constant.
- [ ] The test stays within the test speed budget.

## Test plan
- Run the fast suite and the mutation check on a copy.

## Implementation
- The pure-constant test moved from `tests/ui/test_0017_persist_drafts.py` to the new non-UI module `tests/test_0052_draft_clock_pause_offset.py` (test `test_adr_0052_clock_pause_offset_stays_below_the_debounce_time`); it runs in the default fast run.
- The constant `CLOCK_PAUSE_OFFSET_BELOW_DEBOUNCE_MS` now lives in the new helper `tests/draft_timing.py`, imported by both the UI module and the new test, so one definition feeds both.
- Tests: new test 1 passed (0.02 s, inside the speed budget); backend `-p no:tach --ignore=tests/ui` 630 passed; `tests/ui/test_0017_persist_drafts.py` 16 passed via `scripts/ui_review_env.sh run`; `tach check`; `scripts` and `scripts/bridges` suites run. Mutation check on a `git archive` copy, twice: `// 2` to `* 2` in `tests/draft_timing.py` fails the new test.
- Open question: ADR 0017 or 0052 for the module name; the file name carries 0017 (the UI module) and the docstring and test name 0052 (drafts).
- Limit: `tests/draft_timing.py` is a helper in `tests/`, found through the `tests/conftest.py` import path.

## Review
- Round 1: feature APPROVED; UI APPROVED; code CHANGES REQUESTED.
- Rework (commit "task: sensitive-store-and-test-naming rework round 1") fixed the code findings; code round 2 APPROVED.
- Outcome: merged into upgrade.  Reports: tasks/done/sensitive-store-and-test-naming/reviews/.
