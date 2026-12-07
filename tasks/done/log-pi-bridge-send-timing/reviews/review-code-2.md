# Code review round 2: log-pi-bridge-send-timing (rework commit e7658dc on 82871b6)

Verdict: APPROVED

Tests: `.venv/bin/python -m pytest -q -p no:tach scripts/bridges` -> 51 passed in 6.0 s.

## Round 1 findings

1. Logger name duplicated: FIXED. `LOGGER_NAME = "pi_bridge"` is defined once in `scripts/bridges/config.py:18`. It is used by `daemon.py:112`, `pi_rpc.py:101`, `scripts/pi_bridge.py:54` and `test_pi_rpc.py` (import line 24; `caplog.set_level` at lines 400 and 420). `rg '"pi_bridge"' scripts` finds only the definition.
2. `assert session.timings is not None`: FIXED. No such assert remains. The `_Session.timings` field is removed. `_SendTimings` is passed as an argument through `_send_locked`, `_collect_reply` and `_read_record`. The read helper checks only `if line:`.
3. `SLOW_PI` repeated literal: FIXED. `FAKE_PI_DELAY_SECONDS` is the single source; the script uses `RESPONSE_DELAY = RUN_DELAY = DELAY_PLACEHOLDER`, replaced with `repr(FAKE_PI_DELAY_SECONDS)`.

## New checks (agents/REVIEW_CODE.md)

- No code comments added in the rework diff.
- No new magic constants. `NOT_REACHED` is still the only named sentinel.
- Task file updated: logger constant and argument passing noted; limitation 2 now says the feature reviewer runs the live reproduction (pi exists at `~/.nvm/versions/node/v25.6.1/bin/pi`, not on default PATH). Consistent.
- Minor, not blocking: `_send_locked` signature line is long (about 99 characters); wrap it if the linter complains.

## Open for the feature reviewer

Acceptance criterion 2 (reproduce the 85-90 s first-reply delay on a throwaway hub, not 8123/8161, and write the cause) is not done by the implementer. It is not a code issue.
