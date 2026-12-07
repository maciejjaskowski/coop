---
ui_principle: No lost communication
adr: [0044]
findings: []
severity: medium
---

# Log pi bridge lock wait per send and decide on parallel sends

## Problem
`PiRpcBridge.send()` holds one bridge-wide `self._lock` for the whole send. The send-timing timer (task log-pi-bridge-send-timing) starts after the lock is taken, so the queue wait is invisible in the log. Bursts of 6 comments produced replies at 10-56 s, which fits sends queueing behind the lock.

## Owner decision (2026-12-06)
For now sends stay serialized as today. The owner wants to monitor how long sends and lock waits take. No amendment to ADR 0044 is written now. Parallel sends can come back as a new task if the monitored timings show a problem.

## Tasks
1. Log the lock wait time per send (time from `send()` entry to lock acquired). Put it in the existing `send timing` log line (`_SendTimings.describe()` in `scripts/bridges/pi_rpc.py`) as `lock_wait=<seconds>s`.
2. Make the wait observable: it is in the same log line as the other timings, so one `grep` reads all of them.

## Acceptance criteria
- [ ] Each send logs `lock_wait=<seconds>s` in the `send timing` line, also when the send fails.
- [ ] A unit test in `scripts/bridges/test_pi_rpc.py` shows that a second send, started while the first holds the lock, logs a `lock_wait` larger than zero.
- [ ] A way to read the monitored timings is documented (for example in `agents/coop-api.md` or the bridge docstring): `grep "send timing" <daemon log>` shows `total`, `lock_wait`, `first_record`, `response` and `agent_settled` per send. No new tooling.

## Implementation
- `scripts/bridges/pi_rpc.py`: `send()` measures the time from entry to lock acquired and `_SendTimings.describe()` prints it as `lock_wait=<s>s` in the `send timing` line (after `total`). The timing line is now logged for every outcome inside the lock: a paused session and a failed process start also log it (before, they did not). Sends stay serialized (owner decision); no ADR 0044 amendment.
- Docs: the module docstring of `pi_rpc.py` describes the line and `grep "send timing" <bridge log>` (fields `total`, `lock_wait`, `first_record`, `response`, `agent_settled`). No new tooling.
- Tests (`scripts/bridges/test_pi_rpc.py`): second send started while the first holds the lock logs `lock_wait` >= fake delay; uncontended send logs near-zero `lock_wait`; paused send logs the line. All 3 fail against the old module.
- Run: `.venv/bin/python -m pytest -q -p no:tach scripts/bridges` (54 passed); main suite 321 passed, 1 skipped.

## Known limitations
- `total` and the other stage timings still start after the lock is held; `lock_wait` is separate, so user-visible latency is `lock_wait` + `total`.

## Review
Round 1: feature reviewer APPROVED (commit 4eb43f2); code reviewer APPROVED with nits (non-blocking). UI reviewer not applicable (backend and bridge script only). Reports in `tasks/done/log-pi-bridge-lock-wait-and-parallel-sends/reviews/`.
- No template change, so no template version bump.
