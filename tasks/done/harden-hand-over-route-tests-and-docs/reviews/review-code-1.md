# Code review 1: harden-hand-over-route-tests-and-docs

Verdict: APPROVED (low nits only)

## REVIEW_CODE checks
- Code comments: none added in the diff.
- Magic constants: new ones are named (`LOADED_MACHINE_WAIT_SECONDS`, `DELAYS_BEFORE_THE_AGENT_SETTLES`, `LOGGED_SECONDS_PRECISION`, `ROUNDING_ERRORS_IN_A_LOGGED_DIFFERENCE`). `LOADED_MACHINE_WAIT_SECONDS` is test-only, acceptable.
- `agents/coop-api.md` in sync with `hand_over.py` (400/404, no side effect, POST 400).
- `agents/architecture.md` flags: not affected.
- Private cross-module use: none. `test_pi_rpc.py` now imports the public `LOGGED_SECONDS_DECIMALS`.
- Unrelated changes: none. Task file moved from `todo` to `review` only.
- `_doc_refusal` is a clean shared helper; check order under `write_lock` is unchanged.

## Nits (low, do not block)
1. `test_adr_0047_send_logs_durations_and_spawn_flag`: ADR 0047 is "reply kind thinking vs final". No ADR names `agent_settled` or the timing log. Confirm the number or use 0044 (the bridge ADR).
2. `test_daemon.py`: `LOADED_MACHINE_WAIT_SECONDS` sits apart from the other constants after extra blank lines; move it next to `TEST_POLL_INTERVAL_SECONDS`.
3. Existing comments in `routes_docs.py` and `test_daemon.py` (`_wait_until`) are outside this diff.

## Runs
Suites and `tach check` pass. Flaky tests: 10 of 10 each. Mutations M1 (GET marks read) and M2 (POST without `_doc_refusal`) killed twice each; M3 (margin removed) survives (flake not reproducible).
