---
ui_principle: No lost communication
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: medium
---

# Support hand_over_request in the bridges

## Problem
Bridges do not handle the hand_over_request event, so pi agents time out when the owner hands a thread over.

## Evidence
- [ ] A pi agent answers a hand_over_request within the timeout.
- [ ] Other bridges ignore the event without error.

## Acceptance criteria
- Observed during hand-over-thread-to-a-fresh-agent.

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation
What changed (ADR 0056):
- `scripts/bridges/daemon.py`: a `hand_over_request` line whose `agent_id` is the bridge's own is handled in the doc's worker thread. The bridge asks the Bridge (pi) for the full updated shared note (prompt names the hand-over id; pi must not post it), proposes it with `POST /api/shared-note/propose`, then answers with `POST /api/hand-over/answer`. A request for another agent is ignored, so other listeners and bridges see no change.
- Failure paths (paused doc, `BridgeCrashed`, empty note, refused proposal): the bridge posts a reply in `general` that names the reason, then still answers, so the page shows `done` with no proposal and the owner skips it, instead of a 5-minute time-out. A crash also pauses the doc like a normal comment crash.
- `scripts/bridges/hub_client.py`: `propose_shared_note`, `answer_hand_over`.
- Docs: daemon module docstring, `agents/coop-api.md` (`hand_over_request`).

Tests (`scripts/bridges/test_daemon.py`, 6 new `test_0056_hand_over_*`): answered with proposal, other agent ignored, crash, empty note, paused doc, refused proposal. Mutation-checked on a `git archive` copy (6 mutants, all killed). Backend 501 pass, scripts 144 pass, bridges 108 pass.

Open questions and limits:
- The hub has no error field on the answer, so a failure is signalled by the `general` reply plus an answer with no proposal. A `failed` status needs a hub and UI change (not made).
- The bridge does not enforce HAND_OVER_TIMEOUT_SECONDS on pi; a pi turn longer than 5 minutes still shows timed out (the late answer is refused by the hub with 404 and logged).
- No ADR amendment written.

### Rework round 1
- 1: `posted_own_reply` during a hand-over turn is a failure (no propose, `general` reply naming the reason, answer with no proposal). Test `test_0056_own_reply_during_hand_over_is_a_failure_with_no_proposal`.
- 2: a request is handled only while the hub shows it as the open, pending hand-over (`HubClient.open_hand_over`, from `GET /api/state`). A replay after an answer, a stop or a time-out is ignored. Test `test_0056_answered_hand_over_is_not_handled_again_after_a_cursor_replay`.
- 3: the state route is the named constant `STATE_ROUTE` in `hub_client.py`. 4: the `coop-api.md` bridge text is its own paragraph. 5: `_NoteBridge` subclasses `FakeBridge.send`. 6: Proposed amendment appended to ADR 0056.
- Limit: the hand-over turn does not carry the owner's agent instructions block.
- Limit: a hub read failure of the state is logged and the request is skipped, so the owner sees a time-out.

## Review
Round 1: feature CHANGES REQUESTED, code CHANGES REQUESTED; 2 MUST (own reply during a hand-over turn must be a failure; a replayed request must not be handled after answer, stop or time-out) and 4 SHOULD (route constant, own paragraph in `agents/coop-api.md`, `_NoteBridge` copy of `FakeBridge`, ADR amendment). UI N/A (no markup change).
Round 2 (commit 15121ac): feature APPROVED, code APPROVED. All findings fixed; reports in `tasks/done/support-hand-over-request-in-bridges/reviews/`.
Outcome: merged. Non-blocking notes became follow-up tasks: hand-over turn lacks owner agent instructions; hub state read failure shows the owner a time-out; `open_hand_over` fetches the whole `/api/state`.
