---
ui_principle: No lost communication
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
---

# Tell the owner when the hub state read fails during a hand-over

## Problem
When the bridge cannot read the hub state to check the open hand-over request, it logs and skips the request. The owner then sees a time-out with no reason.

## Evidence
- Reviews of `support-hand-over-request-in-bridges` (feature 2 finding 1, code 2 finding 2), reports in `tasks/done/support-hand-over-request-in-bridges/reviews/`.

## Acceptance criteria
- [ ] A state read failure leads to a visible failure signal (answer with no proposal and a general reply naming the reason), not a silent time-out.

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation
- `scripts/bridges/daemon.py`: `_is_open_hand_over` no longer swallows a state read error. `_handle_hand_over` catches it, logs, posts the failed hand-over reply in General naming the reason (`the bridge could not read the hub state (<error>)`), and still answers the request, so the owner sees a done hand-over with no proposal instead of a time-out. Module docstring updated.
- Test: `test_0056_failed_hub_state_read_answers_the_hand_over_and_names_the_reason` in `scripts/bridges/test_daemon.py`. Mutation-checked: dropping the report makes it fail (twice).
- Tests: `-q scripts/bridges` 113 passed; `tach check` OK.
- Docs: no change needed (coop-api.md, architecture.md, CONTEXT.md, tach.toml do not describe the state-read path; ADR 0056 amendment already says failures reply in General and still answer).
- Limitation: if the hub is wholly unreachable, the report and the answer also fail (logged) and the owner still sees a time-out.

### Rework round 1
- Hub: `POST /api/hand-over/answer` now returns 409 `hand-over is not pending` for a done or timed-out request and appends no line (`src/interactive_docs/hand_over.py`, `agents/coop-api.md`).
- Bridge: after a state read failure it answers first and posts the General reply only if the hub accepted the answer, so a replayed done or timed-out request draws no false reply and no duplicate answer line. The reply uses a fixed reason with no raw error text (the error is logged). Module docstring re-wrapped and updated.
- Tests: hub tests for done and timed-out refusal; bridge test `test_0056_replayed_done_hand_over_with_failing_state_read_posts_no_reply`.
- Residual risk: a still-pending request replayed during a hub blip is answered with a failure reply even if the agent would have produced a note; the request is the one the owner is waiting on, so this is the intended outcome.

## Review
Three rounds. Feature, code reviewers; UI not applicable (no markup change). Reports in `tasks/done/tell-the-owner-when-hub-state-read-fails-during-hand-over/reviews/` (round 2 reports were not kept).
- Round 1 (174e455), CHANGES REQUESTED. Feature: (1, medium) a replayed done or timed-out request during a hub blip would draw a false General reply and a duplicate answer line; (2, low) the reply held raw exception text. Code: (1, low) overlong docstring line; (2, low) docstring must say the bridge answers without knowing the request is open. Rework: hub refuses a non-pending answer with 409; the bridge answers first and reports only if accepted; fixed reason text; docstring re-wrapped.
- Round 2, CHANGES REQUESTED (low): (1) mutant `+ str(e)` survived because the test checked only a substring; (2) one overlong line in `agents/coop-api.md`. Both fixed in afcf1ca.
- Round 3 (afcf1ca), feature and code APPROVED. Test asserts the exact reason and the absence of the raw error; both mutants killed.
- Outcome: merged. Residual risk (documented above): a still-pending request replayed during a hub blip gets a failure reply, which is intended. No follow-ups.
