# Feature review 1 - stop-multiplying-poll-chains

Verdict: APPROVED

Checked: diff `upgrade...HEAD`, all callers of poll()/refreshState, backend pytest (667 passed), tach check (ok), UI test (1 passed, 22-25 s).

Findings (none blocking):
1. Single chain holds. `poll()` has one caller (the initial `poll();` at the end of the script). `refreshState()` never schedules a timer and catches all errors, so `poll()` always reaches `clearTimeout` and `setTimeout`. `postHandOverJson`, `startHandOver` and `stopHandOverAgent` only call `refreshState()`.
2. No regressions seen. State refresh after an action still runs (awaited `refreshState()`). The stale-response guard (`stateRequestSequence`, `lastAppliedStateSequence`, `dropStoppedListeners`) is unchanged and sits in `refreshState()`. The `listeners.stop_failed` toast path in `stopHandOverAgent` is unchanged. Small timing change: an action refresh does not reset the poll timer, which is fine.
3. Test is meaningful. Mutants run on a temp copy (deleted), each twice:
   - `postHandOverJson` -> `poll()` plus `clearTimeout` removed (the original bug): FAILS (`17 <= 4+1`, `15 <= 3+1`).
   - `refreshState()` schedules `setTimeout(poll)` itself: FAILS (`25 <= 9+1`, `28 <= 9+1`).
   - `postHandOverJson` -> `poll()` only (clearTimeout kept): passes both runs. Equivalent mutant: `clearTimeout` keeps one chain, so behavior is correct.
   - `clearTimeout` removed only (actions use `refreshState`): passes both runs. Also equivalent: no extra chain can start.
   So the test detects chain multiplication, not each single defence. Acceptable, because behavior is what matters. AC1 and AC2 are two defences of one invariant; the test covers them only together.
4. Jitter tolerance of 1 request in a 10 s window (about 4 requests) is small but tight enough: mutants give 3-6 times more requests. Runs were stable (before = 3-4). Low flake risk. The request listener from window 1 stays attached in window 2 but writes to its own list, so it is harmless.
