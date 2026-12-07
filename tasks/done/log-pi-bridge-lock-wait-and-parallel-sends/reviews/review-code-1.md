# Code review 1: log-pi-bridge-lock-wait-and-parallel-sends (commit 4eb43f2)

Verdict: APPROVED

## Checks
- Comments: the diff adds no `#` comments. New text is in the module docstring (existing repo style). OK.
- Magic constants: new test values are named (`LOCK_HELD_DEADLINE_SECONDS`, `LOCK_POLL_SECONDS`, reuse of `FAKE_PI_DELAY_SECONDS`). No new production constants. OK.
- Docs in sync: the module docstring describes the `send timing` line with `lock_wait` and `grep "send timing"`, as the task allows. `agents/coop-api.md` and `agents/architecture.md` do not mention the timing line or any changed flag. ADR 0044 unchanged (sends stay serialized). OK.
- Failure paths:
  - Paused session: same `BridgeCrashed`; `paused` set True again (already True). Now also logs the timing line (intended).
  - Start failure (`_start_session` raising `BridgeCrashed`): `session` stays None, so no pause is set, same as before. Now also logs (intended).
  - Crash in `_send_locked`: session paused, re-raised, as before.
  - The `session is not None` guard is needed because `_start_session` moved into the `try`. Correct.
- `lock_wait` = entry to lock acquired; `total` and other stages start after the lock. Documented as a known limitation in the task file.
- Language: `lock_wait` is clear; no CONTEXT.md conflict.

## Tests
`.venv/bin/python -m pytest -q -p no:tach scripts/bridges` (sandbox off): 54 passed.

Mutation check in a temp copy (worktree untouched):
- `lock_wait = 0.0`: contention test fails. Caught.
- `lock_wait = 0.001` constant: contention test fails. Caught.
- Constant `lock_wait=1.000s` in output: uncontended test fails. Caught.
- Remove `session.paused = True`: 4 existing pause tests fail. Caught.
- No-op `pass` before the log call survives (equivalent mutant, expected).

## Nits (not blocking)
- `test_paused_send_logs_timing_with_lock_wait` only asserts the `lock_wait` key exists, not its value. It still fails on the old module (no log on the paused path), so it is a valid regression test.
- The contention test depends on wall time (>= 0.05 s). The first send holds the lock about 0.1 s after the poll sees it, so the margin is fine; low flake risk on a loaded machine.
- Repo hygiene: `git status` in the worktree shows `MM scripts/bridges/pi_rpc.py` (index differs from HEAD in the reverse direction; working tree equals HEAD). Not caused by this review; check the index before merging.
