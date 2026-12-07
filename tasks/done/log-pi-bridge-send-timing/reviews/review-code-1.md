# Code review round 1: log-pi-bridge-send-timing (commit 82871b6)

Verdict: CHANGES REQUESTED (two small items; no blocker in behaviour)

Tests: `.venv/bin/python -m pytest -q -p no:tach scripts/bridges` -> 51 passed in 5.6 s.
New test `test_send_logs_durations_and_spawn_flag` takes 0.23 s; the crash test is negligible. Speed budget OK.

## Findings

1. Duplicated magic string (should fix). Logger name `"pi_bridge"` is now defined twice: `scripts/bridges/daemon.py:112` and `scripts/bridges/pi_rpc.py:100`. Both must stay equal for the log to land in the same stream. Define one constant (for example `LOGGER_NAME` in `bridges/config.py`, which already holds shared bridge constants) and use it in both modules and in the tests (`caplog.set_level(..., logger="pi_bridge")` and `"send timing"` literals). No private cross-file import is needed.
2. `assert session.timings is not None` in production paths (`_send_locked`, event loop). Two asserts guard a state that `send()` always sets. Asserts vanish under `python -O`, and `_Session.timings` as an optional field mutated by `send()` is hidden coupling. Prefer passing `timings` as an argument through `_send_locked` / the read helper, or make the field non-optional. Then the asserts and the `session.timings is not None and line` check in the read helper go away. (Smaller than 1; fix or justify.)

## Checks

- No code comments added. Naming is clear (`_SendTimings`, `mark_*`, `describe`).
- Constants: `NOT_REACHED = "n/a"` is named. The log format string is inline once at the call site and the `describe()` f-string; acceptable as one format, not configuration. Test delay `FAKE_PI_DELAY_SECONDS` is named, but `SLOW_PI` repeats `0.05` in its own script (`RESPONSE_DELAY, RUN_DELAY = 0.05, 0.05`); the script is a separate process string, so it is hard to share. Could interpolate the constant into the script; optional.
- Docs in sync: ADR 0044 mentions logging only as "logging to the doc data directory" (line ~262); it does not describe log content, and the task states no amendment is needed. `agents/architecture.md` and `agents/coop-api.md` do not mention bridge log lines or timing; no flags or API changed. In sync.
- Duplication: none beyond finding 1. No private cross-file imports.
- Flakiness: the tests assert only lower bounds (`>= 0.05`, ordering). `time.sleep` never returns early and `time.monotonic` is monotonic, so these cannot fail from slow CI; no upper bound is asserted. `agent_settled >= response + delay`: the fake sleeps RUN_DELAY after writing the response, and `response` is stamped when the parent reads it, so the inequality holds. Not flaky. The `finally: bridge.restart(...)` cleans up the process.
- `_timing_fields` parses the log by splitting on `=`; it works with the current format, but a doc id containing spaces or `=` is not an issue because it parses only the text after `send timing `. OK.
- Test file names vs ADR: tests live in the existing `test_pi_rpc.py`; no new ADR-named file needed.
- Task file / prioritized.csv: task moved todo -> review, line removed from `tasks/prioritized.csv`; consistent. Known limitation (second acceptance criterion, reproduce 85-90 s delay, not done because `pi` binary absent) is stated honestly; the task needs a follow-up or a manual run before it can be called fully done. Reviewer should not accept the task as complete on criterion 2 without that follow-up.
- Behaviour: the timing log is in `finally`, so it is also logged for `BridgeCrashed`; the paused-session path raises before `timings` use, so no log there (fine). Timer starts after the lock is taken, so lock wait is excluded; correct for "send" time, but worth knowing when comparing with the 85-90 s user-visible delay.
