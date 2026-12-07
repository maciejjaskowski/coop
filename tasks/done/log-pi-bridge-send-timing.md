---
ui_principle: No lost communication
adr: [0044]
findings: []
severity: low
---

# Log pi bridge send timing

## Problem
On 2026-12-06 the first replies of the pi bridge on hub 8123 (group `pi-dev`, doc `pi-bridge-smoke-test`) took 85-90 s, against about 10 s before. `~/interactive-docs-data/pi-bridge.log` has no timing, so spawn time, provider time and tool time cannot be told apart.

## Acceptance criteria
- [ ] For each send, the bridge logs: total duration, time to the first record, time to the `response` record, time to `agent_settled`, and whether the send spawned the `pi` process.
- [ ] The 85-90 s first-reply delay is reproduced on a throwaway hub (not 8123 or 8161) and its cause is written in the task notes.

## Test plan
- Unit test with a fake pi that waits before each record: the log holds each duration.
- Manual: run a throwaway hub and bridge, comment on a fresh doc, read the timings.

## Implementation
- `scripts/bridges/pi_rpc.py`: every `send()` logs one INFO line on logger `pi_bridge`: `doc <doc>: send timing total=… first_record=… response=… agent_settled=… spawned_process=<bool>`. Stages not reached (crash, rejected prompt) show `n/a`. The line is logged also when the send raises `BridgeCrashed`.
- `first_record` is the first record read after the prompt write; with the pi RPC protocol this is the `response` record, so it is close to `response`.
- Logger name `pi_bridge` is now one constant, `LOGGER_NAME` in `bridges/config.py`, used by daemon, bridge, entry script and tests. Timings are passed as an argument (no optional session field).
- Tests (`scripts/bridges/test_pi_rpc.py`): fake pi with delays before the response and before `agent_settled`; a crashing fake pi. Run: `.venv/bin/python -m pytest -q -p no:tach scripts/bridges` (51 passed). Both new tests fail against the old module.
- No ADR 0044 amendment (the task does not ask for one).

## Reproduction of the 85-90 s delay (criterion 2)
Setup: throwaway hub on 127.0.0.1:8251 (temp `INTERACTIVE_DOCS_DATA`), group `pi-repro`, bridge from this worktree with the default skill prompt, pi 1.8.0 (`~/.nvm/versions/node/v25.6.1/bin`). Docs: `small-doc` (1 section), `big-doc` and `big-doc-two` (40 sections of about 3 KB each). Stopped by PID and temp data deleted afterwards; 8123 and 8161 untouched.

Single sends (`send timing` lines; `post` = comment posted to reply landed):
| Attempt | spawned | total | first_record/response | agent_settled |
|---|---|---|---|---|
| small doc, greeting | yes | 7.2 s | 0.46 s | 7.2 s |
| big doc, "read section 17 via API" (tool use) | yes | 20.0 s | 0.29 s | 20.0 s |
| big doc, second comment | no | 9.0 s | 0.004 s | 9.0 s |
| small doc, second comment | no | 4.4 s | 0.02 s | 4.4 s |
| big-doc-two, first comment, behind two other sends | yes | 15.6 s | 0.31 s | 15.6 s |

Per send, the time is almost all between `response` and `agent_settled` (provider and tool time). Spawn plus first record is 0.3-0.5 s. A single first reply never exceeded 20 s, so a single 85-90 s send was NOT reproduced.

Burst: 2 comments on each of 3 docs posted within one second (6 sends). Each send took 7.7-12.1 s, but the replies landed 10, 22, 31, 39, 47 and 56 s after posting. The 3-comment burst earlier gave 9, 13 and 29 s (the last doc waited behind two sends, 15.6 s own time).

Cause found: `PiRpcBridge.send()` holds one bridge-wide lock (`self._lock`) for the whole send, so sends for all docs run one after another. A comment waits for every send queued before it. Latency grows by about 8-20 s per queued comment, so 85-90 s needs about 5-8 comments or long tool runs queued ahead of it (for example several docs in group `pi-dev` active at once, or an agent doing many tool calls). The new timing starts after the lock is acquired, so this queue wait is NOT visible in the `send timing` line (total stays at 8-20 s while the user waits 56 s).

Conclusion: not reproduced as one slow send (numbers above); the 85-90 s is consistent with queueing behind the bridge-wide lock. Not verified against the original 8123 session, whose log has no timing. Follow-up suggested (not done here): log the lock wait time per send, and decide whether sends for different docs should run in parallel.

## Known limitations
- Criterion 2 is answered with a recorded not-reproduced-as-single-send result plus the queueing finding above. The lock wait is not part of the logged timings.

## Review
- Code review r1: CHANGES REQUESTED (fixed in e7658dc).
- Code review r2: APPROVED.
- Feature review r1: CHANGES REQUESTED (criterion 2; fixed in 21d4db0).
- Feature review r2: APPROVED.
- UI review: skipped on purpose, no UI files changed.
- Follow-up: tasks/todo/log-pi-bridge-lock-wait-and-parallel-sends.md
