---
ui_principle: No surprises
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
priority: P2
---

# Make hand-over stop use the stale-response guard

## Problem
`stopHandOverAgent` does not use the stale-response guard of `stopListener`, so an older slow `GET /api/state` poll can show a stopped agent again once. Related: a reordered older response can also re-show the agent once, because any newer response deletes the memory entry.

## Evidence
- Follow-up from feature review 1 of listener-stop-ux (finding 2 and 1).

## Acceptance criteria
- [ ] Hand-over stop hides the agent for responses requested before the clear; a test holds a state response across the hand-over stop and the agent stays hidden.

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation
- Template v131. `stopHandOverAgent` now checks the clear call and, on 2xx, calls the new `rememberStoppedListener()`, shared with `stopListener()`.
- `poll()` ignores a state response older than one already applied (`lastAppliedStateSequence`). Without it the hand-over stop's own `poll()` deleted the memory entry and the held older response re-showed the agent (the "reordered older response" in the Problem).
- Tests (`tests/ui/test_0011_0056_stop_agent_from_the_thread.py`): older response released after the stop (hand-over stop stays hidden); older response released before the newer one (needs the remembered stop). `HeldStateResponse` got `hold_count`, `wait_until_held(count)` and `release(index)`.
- Mutation check (temp copy restored, each twice): no `rememberStoppedListener` call fails the second test; no `lastAppliedStateSequence` skip fails the first test.
- Ran: that UI file (-k hand_over, 2 passed); backend 651 passed; scripts 172 passed (no stale-CSV failures here); tach OK.
- Rework round 1: a failed hand-over stop (non-2xx or network error) keeps the agent and shows `listeners.stop_failed` in `#resolve-save-error` (same key as the list stop). `stopHandOverAgent` now reuses `postHandOverJson`, which takes an `onOk` step (the remember call must run before the poll) and returns the response. Failed-stop UI tests at 375/768/1440 for 500 and network error; the two new stale-response tests moved below the `hand_over_stop()` helper.
- Limitation/open: `poll()` called from the hand-over actions also schedules its own timer, so poll chains can multiply (pre-existing, not changed). Markup unchanged: no screenshots.

## Review
- Feature review: round 1 APPROVED, round 2 APPROVED (non-blocking: poll chains multiply; filed as stop-multiplying-poll-chains-from-hand-over-actions).
- Code review: round 1 CHANGES REQUESTED (stopHandOverAgent duplicated the POST in postHandOverJson; helper defined after its first use in the test file), fixed in 17e8832; round 2 APPROVED.
- UI review: round 1 CHANGES REQUESTED (a failed hand-over stop was silent: now shows listeners.stop_failed, with failed-stop tests), round 2 APPROVED.
- Follow-ups: stop-multiplying-poll-chains-from-hand-over-actions (P2), test-that-hand-over-stop-remembers-the-stop-only-on-a-2xx-response (P3).
- Outcome: merged with template version renumbered v127 -> v131. Reports in `tasks/done/hand-over-stop-and-armed-test/reviews/` (round 2 reports were not found in the review folder), screenshots in `tasks/done/hand-over-stop-and-armed-test/`.
