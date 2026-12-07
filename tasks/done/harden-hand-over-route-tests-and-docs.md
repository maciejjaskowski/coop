---
ui_principle: No lost communication
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
---

# Harden hand-over route tests and docs

## Problem
Six low findings from the review of batch `bridge-hand-over-hardening` (reports in `tasks/done/bridge-hand-over-hardening/reviews/`).

## Evidence
- review-feature-1.md findings 1, 2, 3; review-code-1.md findings 1, 2, 3.

## Acceptance criteria
- [ ] A test proves `GET /api/hand-over` has no mark-read side effect: reply unread, call the route, comment still unread via `/api/state` (`_unread_reply_ids`).
- [ ] ADR 0056 mentions the read route `GET /api/hand-over?doc=` (as a Proposed amendment only; agents never accept ADRs).
- [ ] `scripts/bridges/hub_client.py` module docstring is re-wrapped (no over-long line).
- [ ] The new route catches `ValueError` for a bad slug, but sibling POST routes do not (nit): make them consistent or record why not.
- [ ] `ROUNDING_ERRORS_IN_A_LOGGED_DIFFERENCE` and `LOGGED_SECONDS_PRECISION` are in production `pi_rpc.py` but used only by the test: move them to the test or share them. A margin of 0 flakes, so the margin must stay.
- [ ] `test_send_logs_durations_and_spawn_flag` and `test_0056_failed_hub_state_read_answers_the_hand_over_and_names_the_reason` each failed once under load (not reproduced): make them robust (the gap assertion may need a different basis than a late read of two records).

## Test plan
- A test per acceptance criterion; each fails without the fix. For the flaky tests: run 15 times under CPU load.

## Implementation
What changed:
- `src/interactive_docs/hand_over.py`: one helper `_doc_refusal` (400 `bad doc slug`, 404 `unknown doc`) now serves `GET /api/hand-over`, `POST /api/hand-over` and `POST /api/hand-over/answer`. The POST routes no longer give 500 for a hostile slug, so the three routes are consistent.
- Tests: `test_adr_0056_hand_over_route_does_not_mark_replies_read` (an unread reply stays unread in `/api/state` `_unread_reply_ids` after the route call) and `test_adr_0056_hand_over_post_routes_refuse_a_bad_doc_slug_like_the_read_route`.
- ADR 0056: "Amendment 2 (Proposed)" for the read route. Only the human accepts it.
- `agents/coop-api.md`: bad slug is 400, no side effect, POST routes also 400.
- `scripts/bridges/hub_client.py`: module docstring re-wrapped.
- `scripts/bridges/pi_rpc.py`: `LOGGED_SECONDS_PRECISION` and `ROUNDING_ERRORS_IN_A_LOGGED_DIFFERENCE` moved to `test_pi_rpc.py` (margin kept). `LOGGED_SECONDS_DECIMALS` stays.
- Flaky tests: `test_adr_0047_send_logs_durations_and_spawn_flag` (renamed with the ADR number) now asserts `agent_settled >= 2 * delay - margin` and `agent_settled >= response`; a late read of the response record cannot break that. `test_0056_failed_hub_state_read_...` now waits for the failure reply itself, because the bridge answers before it posts the reply, so `done` did not prove the reply existed. It uses `LOADED_MACHINE_WAIT_SECONDS`.

Tests run: `pytest -q -p no:tach --ignore=tests/ui` 618 passed; `pytest -q scripts` 156 passed; `tach check` passes. Both flaky tests passed 15 of 15 in a loop on a busy machine.
Mutations (git archive copy, each run twice, all killed): GET route marks replies read; POST routes lose the ValueError catch; `mark_settled` set to the response time.
Open questions: none. Limits: the flake was not reproduced, so the fix rests on removing two race bases, not on an observed failure.
Note: `fetch-only-the-hand-over-field-in-open-hand-over` is already in `tasks/done/`; no work was needed.

## Review
- Rounds: 1 (feature, code; UI N/A, no template change). Final verdicts: feature APPROVED r1, code APPROVED r1 (commit 366a897).
- Findings (all low nits, none blocking): `test_adr_0047_send_logs_durations_and_spawn_flag` carries ADR number 0047, which covers reply kind not timing logs (filed as follow-up); `LOADED_MACHINE_WAIT_SECONDS` in `test_daemon.py` sits apart from `TEST_POLL_INTERVAL_SECONDS` (filed as follow-up); the margin in the duration test is unproven: mutation M3 (margin removed) survived 15 runs because the flake does not reproduce (noted in the first follow-up).
- Outcome: approved. Mutations M1 (GET marks read) and M2 (POST without `_doc_refusal`) killed twice each. Flaky tests passed 10 of 10 each.
- Reports in `tasks/done/harden-hand-over-route-tests-and-docs/reviews/`.
