---
ui_principle: Honest status
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
priority: P2
---

# Tidy the armed stop second-click test

## Problem
Non-blocking finding from the review of show-danger-colour-and-announce-armed-hand-over-stop. In `tests/ui/test_0056_armed_hand_over_stop_is_danger_and_announced.py`, the last assertion of `test_adr_0056_second_click_stop_clears_the_announcement` is weak (`count() == 0 or ...`), so it passes in more than one state. The `STOP_ANY` constant exists only for that assertion.

Note only: after a click elsewhere or a confirmed stop, keyboard focus is on BODY. This is expected, no change is requested.

## Acceptance criteria
- [ ] The last assertion of `test_adr_0056_second_click_stop_clears_the_announcement` checks one exact state.
- [ ] `STOP_ANY` is removed, or used by more than that one assertion.

## Test plan
- Run the test file, then mutate the second-click handling (twice) and confirm the test fails.

## Implementation
- `test_adr_0056_second_click_stop_clears_the_announcement` now waits for the stop button to detach and asserts `count() == 0` (the exact state after a confirmed stop). `STOP_ANY` removed.
- Mutation (temp copy restored, twice): clear call URL broken (`/api/listeners/clearx`), so the announcement clears but the button stays: test fails both times.
- Ran: whole file 24 passed. Test-only change: no template change, no screenshots.

## Review
- Reviewed together with make-hand-over-stop-use-the-stale-response-guard: feature rounds 1 and 2 APPROVED; code round 1 CHANGES REQUESTED (no finding on this test), round 2 APPROVED; UI review N/A for this task (test-only).
- Outcome: merged. Reports in `tasks/done/hand-over-stop-and-armed-test/reviews/`.
