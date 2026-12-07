---
ui_principle: No lost communication
adr: [adr/0047-reply-kind-thinking-vs-final.md]
findings: []
severity: low
---

# Tidy the low findings of the thinking-before-reply change

## Problem
Code review 2 of post-pi-thinking-before-reply left low items: daemon.py line 91 is 108 chars (reflow the docstring paragraph); test name in test_daemon.py line 220 is 115 chars (shorten, e.g. test_adr_0047_unhanded_thinking_is_posted_before_the_final_reply). Also test_pi_rpc.py::test_send_logs_durations_and_spawn_flag failed once in one full scripts run and passed on three reruns (timing flake); make it deterministic.

## Evidence
- [ ] The two long lines are under 100 chars.
- [ ] test_send_logs_durations_and_spawn_flag passes 20 runs in a row.

## Acceptance criteria
- Review files in tasks/done/post-pi-thinking-before-reply/reviews/.

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation
- The two long lines were already short on `upgrade` (daemon.py line 91 is 76 chars, the test name in test_daemon.py line 220 is 91 chars). No change needed.
- Flake root cause: the bridge logs each stage with `:.3f` rounding. The test compared `agent_settled >= response + 0.05` on two independently rounded values, so rounding could push the right side up to 0.001 s above the left side. Fix in `scripts/bridges/test_pi_rpc.py`: compare the settled-minus-response gap with the named tolerance `LOGGED_SECONDS_PRECISION` (0.001). No sleeps added.
- Tests: `-p no:tach --ignore=tests/ui` 450 passed; `scripts` 132 passed; `scripts/bridges` 96 passed; the flaky test passed 20 of 20 runs.
- Open questions: none. Limits: the 20-run check shows stability, but the old failure was rare, so the proof is the analysis above.

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (test only). Reports in `tasks/done/tidy-thinking-order-lows-in-pi-bridge/reviews/`.
Merge: `upgrade` merged into the branch with no conflicts. No template change, so no version bump.
Non-blocking follow-ups from the code review:
- `LOGGED_SECONDS_PRECISION` in `scripts/bridges/test_pi_rpc.py` repeats the `.3f` format of `pi_rpc.py` with no link; share one constant.
- The tolerance bound is exact, so float subtraction could land a few ulp under; add a margin or compare integer milliseconds.
