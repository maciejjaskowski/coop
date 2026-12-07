---
ui_principle: No surprises
adr: [adr/0044-pi-rpc-bridge-redispatch.md]
findings: []
severity: low
priority: P2
---

# Rename the send-logs-durations test to the ADR that covers it

## Problem
`test_adr_0047_send_logs_durations_and_spawn_flag` carries ADR number 0047. ADR 0047 is "reply kind thinking vs final". No ADR names `agent_settled` or the timing log. The number is wrong (code review 1 nit 1, `tasks/done/harden-hand-over-route-tests-and-docs/reviews/review-code-1.md`).

## Acceptance criteria
- [ ] The test name carries 0044 (the pi-rpc bridge ADR), or the orchestrator confirms another ADR that covers timing logs. The ADR-coverage hook still passes.

## Observation (not a separate task)
The margin `ROUNDING_ERRORS_IN_A_LOGGED_DIFFERENCE` in the duration test is unproven. Mutation M3 (margin removed) was not killed in 15 runs, because the flake does not reproduce. A margin of 0 is believed to flake, so keep the margin. If the flake ever shows, record the run and prove the margin then.

## Test plan
- `.venv/bin/python -m pytest -q scripts/bridges` passes. `ADR test coverage` pre-commit hook passes.

## Implementation
- `scripts/bridges/test_pi_rpc.py`: `test_adr_0047_send_logs_durations_and_spawn_flag` renamed to `test_adr_0044_send_logs_durations_and_spawn_flag` (0044 is the pi-rpc bridge ADR).
- Tests run: `.venv/bin/python -m pytest -q -p no:tach scripts/bridges` (see below), pre-commit `ADR test coverage` hook passed.
- Open question: no ADR names `agent_settled` or the timing log. The orchestrator may confirm 0044 or file an ADR. The `ROUNDING_ERRORS_IN_A_LOGGED_DIFFERENCE` margin is kept, as the task says.
- Limits: none.

## Review
Round 1: feature APPROVED, code APPROVED (low non-blocking findings, filed as follow-ups), UI N/A (tests, docs and a template header comment only). Reports in `tasks/done/test-and-doc-tidy/reviews/`.
Merge: `upgrade` merged into the branch (batch `test-and-doc-tidy`, six tasks); no template body change, so no version renumber. CSV regenerated.
Follow-up: `scripts/check_adr_test_coverage.py` scans only `tests/`, not `scripts/bridges`.
