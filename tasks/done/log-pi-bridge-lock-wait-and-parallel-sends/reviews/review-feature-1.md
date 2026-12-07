# Feature review 1: log-pi-bridge-lock-wait-and-parallel-sends

Commit 4eb43f2. Verdict: **APPROVED**

## Acceptance criteria
- [x] Each send logs `lock_wait=<s>s` in the `send timing` line, also on failure. `send()` measures entry-to-lock time; the `try/finally` now also covers `_start_session` and the paused check, so failed starts and paused sends log it. Paused test covers it.
- [x] Unit test: second send started while first holds the lock logs `lock_wait` > 0 and >= fake delay (`test_send_logs_lock_wait_when_another_send_holds_the_lock`).
- [x] Reading documented in `pi_rpc.py` module docstring: `grep "send timing" <bridge log>`, fields total, lock_wait, first_record, response, agent_settled. No new tooling.
- Owner decision respected: sends stay serialized, ADR 0044 not amended (diff touches no ADR), no parallelism added.

## Independent verification
- `.venv/bin/python -m pytest -q -p no:tach scripts/bridges`: 54 passed (5 further runs, all 54 passed).
  One earlier run had 1 failure in the pre-existing `test_send_logs_durations_and_spawn_flag` (timing assertion, first cold run, not reproduced in 6 later runs). Likely timing flake, not caused by this change; not blocking.
- Full suite: 321 passed, 1 skipped.
- Reverted `pi_rpc.py` to HEAD~1 in a temp copy: exactly the 3 new tests fail (contended, uncontended, paused), 51 pass.
- Real contention drive (fake pi that sleeps 1 s per message, 3 docs sent 0.1 s apart, no hubs or real pi touched). Actual log lines:
  - `doc d0: send timing total=1.032s lock_wait=0.000s ... spawned_process=True`
  - `doc d1: send timing total=1.033s lock_wait=0.930s ...`
  - `doc d2: send timing total=1.039s lock_wait=1.863s ...`
  Queue wait grows per queued send, as expected. (My ad-hoc fake pi emitted a simplified protocol so response/agent_settled show n/a; irrelevant to lock_wait.)

## Notes (non-blocking)
- Limitation stated in the task is accurate: `total` excludes lock wait; user latency = lock_wait + total.
- Docs live only in the module docstring (allowed by the criterion).
- Side effect: copying the worktree to a temp dir triggered a git post-checkout hook (`pre-commit install`) that re-ran against the shared hooks dir; it reported the hooks as already installed. Temp copy removed.
