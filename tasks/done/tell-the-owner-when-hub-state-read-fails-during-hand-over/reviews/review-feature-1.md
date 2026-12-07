# Feature review, round 1: tell-the-owner-when-hub-state-read-fails-during-hand-over (174e455)

Verdict: CHANGES REQUESTED

The acceptance criterion is met. A state read failure now gives a General reply that names the reason, and the hand-over is answered (done, no proposal), not a time-out.

Evidence: `-q scripts/bridges` 113 passed; `tach check` OK; full suite only the 7 known sandbox `test_token_usage` failures (plus `test_free_port` in `-q scripts`, sandbox noise). Mutation checks (copy of 174e455, each run twice): remove the report, remove the answer, swallow the error again, change the reason text. All 4 make `test_0056_failed_hub_state_read_answers_the_hand_over_and_names_the_reason` fail.

Findings
1. (medium) Stale or replayed request risk is back. When the state read fails, the bridge cannot know if the request is still open. It now posts the failed reply and answers anyway. `POST /api/hand-over/answer` (src/interactive_docs/hand_over.py) checks only `hand_over_id` and `agent_id`. It does not check that the status is pending. So a replay of an old, already done or timed-out request (restart, lost cursor) during a hub blip adds a false "could not produce a shared note ... stop this agent" reply in General and a duplicate answer line. The earlier rework in `support-hand-over-request-in-bridges` removed exactly this. Please decide and record it: either accept it as rare (note in the task and ADR 0056), or reduce it (for example retry the read once or twice before reporting; or answer-and-report only when the request line is recent). A test for a replayed done request with a failing read would show the chosen behaviour.
2. (low) The reply contains raw exception text (`str(e)`), for example an httpx message with the hub URL. No secret is in it today (the doc slug and the hub URL only), and the other failure path already does the same, so this is consistent. Note only: if the hub URL ever carries a token, it would reach the owner. Optional: use the `_hub_error_reason` style summary.
3. (info) Safe parts: the answer is hub-validated (id and agent). Failure of the report or of the answer is caught and logged by `_report_failed_hand_over` and `_answer_hand_over`. No change needed.
