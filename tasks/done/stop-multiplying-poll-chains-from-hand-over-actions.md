---
ui_principle: No surprises
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: medium
priority: P2
---

# Stop multiplying poll chains from hand-over actions

## Problem
`poll()` schedules `setTimeout(poll, ...)` in `finally`. `postHandOverJson` and `stopHandOverAgent` also call `poll()`, so every hand-over action adds one permanent extra timer chain and the poll rate grows with each action.

## Evidence
- Follow-up from feature review of make-hand-over-stop-use-the-stale-response-guard (finding 1) and UI review finding 2.

## Acceptance criteria
- [x] Only one poll timer exists: `poll()` clears the timer before it sets a new one.
- [x] Hand-over actions call a refresh that does not schedule a timer.
- [x] A test counts `/api/state` requests per interval after several hand-over actions and the count stays equal to the count before the actions; it fails without the fix.

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation
What changed (template v134, `_template/doc.html`):
- The state fetch and render moved from `poll()` into `refreshState()`, which never schedules a timer.
- `poll()` awaits `refreshState()`, calls `clearTimeout(statePollTimer)` and sets one new timer, so exactly one chain exists.
- `postHandOverJson` calls `refreshState()`, so `startHandOver` and `stopHandOverAgent` add no chain.
- `agents/ui-inventory.md` section 3 describes `poll()` and `refreshState()`.
- New UI test `tests/ui/test_0056_hand_over_actions_keep_one_poll_chain.py` counts `/api/state` requests in a 10 s window before and after 4 hand-over actions; the count must not grow (tolerance of 1 request for timing jitter).

Tests run:
- Mutation check with the old `doc.html` in a temp copy (deleted): the new test fails (`17 <= 4 + 1`); with the fix it passes.
- Non-UI pytest, scripts, bridges, tach check and the two UI files (results in the hand-back report).

Open questions: none.

Limitations: the test tolerates 1 extra request per window because poll timing jitters.

## Review
- Feature review: round 1 APPROVED.
- Code review: round 1 APPROVED.
- UI review: round 1 APPROVED.
- Mutation checks: removing the original bug (hand-over actions calling `poll()` again) makes the new test fail (17 <= 5). Two single-defence mutants pass, because each defence alone (clearing the timer in `poll()`, or hand-over actions calling `refreshState()`) already prevents multiplication. Jitter tolerance is 1 request per window.
- Follow-up (P3): read-poll-interval-from-config-in-poll-chain-test.
- Outcome: merged with template version v134 (no renumbering). Reports in `tasks/done/stop-multiplying-poll-chains-from-hand-over-actions/reviews/`; screenshots in `tasks/done/stop-multiplying-poll-chains-from-hand-over-actions/screenshots-ui1/`.
