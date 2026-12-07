---
adr: [adr/0047-reply-kind-thinking-vs-final.md]
findings: []
severity: low
---

# Share the logged-seconds format between pi_rpc.py and its test

## Problem
`LOGGED_SECONDS_PRECISION = 0.001` in `scripts/bridges/test_pi_rpc.py` repeats the `:.3f` format used by `_format_seconds` and `describe` in `scripts/bridges/pi_rpc.py`, with no link. If the format changes, the test tolerance goes stale without a failure. The tolerance bound is also exact, so a float subtraction of two logged values (for example 0.113 - 0.063) can land a few ulp under `FAKE_PI_DELAY_SECONDS - LOGGED_SECONDS_PRECISION` and fail by chance.

## Evidence
- Code review 1 of `tidy-thinking-order-lows-in-pi-bridge`, nits 3 and 4.

## Acceptance criteria
- [ ] One named constant in `pi_rpc.py` defines the logged precision (digits or step); the format and the test tolerance both derive from it.
- [ ] The gap assertion has no exact-boundary float risk (small margin, or integer milliseconds).
- [ ] The test still fails when `mark_settled` returns a gap shorter than the fake delay (mutation check).

## Test plan
- `.venv/bin/python -m pytest -q scripts/bridges` passes; run the gap test 20 times.

## Implementation
- `scripts/bridges/pi_rpc.py`: `LOGGED_SECONDS_DECIMALS = 3` drives the format in `_format_seconds`; `describe` now formats `total` and `lock_wait` through `_format_seconds` too (output unchanged). `LOGGED_SECONDS_PRECISION = 10**-LOGGED_SECONDS_DECIMALS` and `ROUNDING_ERRORS_IN_A_LOGGED_DIFFERENCE = 2` are exported.
- `scripts/bridges/test_pi_rpc.py`: imports both; the local copy of the precision is gone. The gap assertion margin is `LOGGED_DIFFERENCE_MARGIN` = two precisions (each of the two logged values may be off by up to half a step, and float subtraction adds a few ulp), so the exact-boundary risk is gone.
- Tests: `.venv/bin/python -m pytest -q scripts/bridges`; the gap test ran 20 times, 20 passes. Mutation (on a `git archive` copy, twice): `mark_settled` returns the response time (zero gap) makes the test fail.
- Open questions: none. Limits: the 50 ms fake delay against a 2 ms margin means a gap shorter by more than 2 ms is caught, not smaller ones.

## Review
Round 1: feature APPROVED, code APPROVED. Reports (batch-level, shared by the 5 tasks of `bridge-hand-over-hardening`): `tasks/done/bridge-hand-over-hardening/reviews/` (review-feature-1.md, review-code-1.md). UI N/A (no markup change).
Findings (low, filed in `harden-hand-over-route-tests-and-docs`): rounding constants live in production pi_rpc.py but only the test uses them; test_send_logs_durations_and_spawn_flag failed once under load (not reproducible).
Outcome: merged.
