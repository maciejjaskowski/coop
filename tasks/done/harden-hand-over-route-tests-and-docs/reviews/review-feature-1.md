# Feature review 1: harden-hand-over-route-tests-and-docs

Verdict: APPROVED

UI review: N/A. The diff against `upgrade` touches no template, HTML or JS file.

## Findings checked
1. GET no-read test: `test_adr_0056_hand_over_route_does_not_mark_replies_read` present. Mutation "GET route marks replies read" fails it (2 of 2 runs).
2. ADR 0056 "Amendment 2 (Proposed)" present, status Proposed, not Accepted.
3. `hub_client.py` docstring re-wrapped, no over-long line.
4. `_doc_refusal` serves GET and both POST routes (400 `bad doc slug`, 404 `unknown doc`). `agents/coop-api.md` updated. New test covers both POST routes. Mutation "POST route without `_doc_refusal`" fails the test (2 of 2).
5. The two constants moved to `test_pi_rpc.py`; the margin stays; `pi_rpc.py` keeps `LOGGED_SECONDS_DECIMALS`.
6. Flaky tests: duration test uses a basis free of a late read; the failure-reply test waits for the reply with `LOADED_MACHINE_WAIT_SECONDS`. 10 of 10 passes each.

## Test runs
- `pytest -q -p no:tach --ignore=tests/ui`: 618 passed
- `pytest -q scripts`: 156 passed; `scripts/bridges`: 117 passed
- `tach check`: passes

## Low notes (do not block)
1. Mutation "margin removed" in the duration test is not killed (0 of 15 failures per run, 2 runs). The flake was never reproduced, so this is expected. The margin is a guard, not a proven need.
2. The new 400 for a bad slug on the POST routes (500 before) is a small behaviour change. It is documented in `coop-api.md` and the ADR amendment.
