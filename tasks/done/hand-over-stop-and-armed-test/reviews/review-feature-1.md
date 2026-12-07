# Feature review 1: hand-over-stop-and-armed-test

Verdict: APPROVED

Checked: both task files, `git diff upgrade...HEAD`, ADR 0056 behaviour (No surprises).

## Evidence
- Backend `pytest -p no:tach --ignore=tests/ui`: 651 passed. `tach check`: OK.
- UI file `test_0011_0056_stop_agent_from_the_thread.py`: 39 passed. UI file `test_0056_armed_hand_over_stop_is_danger_and_announced.py`: 24 passed.
- Independent mutations on a minimal temp copy (each run twice, copy deleted, real worktree untouched):
  - remove `rememberStoppedListener` call in `stopHandOverAgent`: `..._older_response_arrives_before_the_newer_one` fails 2/2.
  - remove the `lastAppliedStateSequence` skip: both new hand-over tests fail 2/2.
  - armed test, clear URL broken for the hand-over stop (`/api/listeners/clearx`): `test_adr_0056_second_click_stop_clears_the_announcement` fails 2/2 (announcement clears, button stays).

## Judgement of lastAppliedStateSequence
In scope: without it the stop's own `poll()` deletes the memory entry (`dropStoppedListeners`) and a held older response re-shows the agent. The task Problem names this reordered case. Correct and safe:
- First poll: sequence 1 > 0, applied.
- Reordered responses: older one is dropped only if a newer one was already applied. A failed newer request (throws) does not advance the counter, so an older success still applies.
- Hub restart: counters are client-side only; server state is untouched. A page reload resets both counters together.
- Overflow: JS number, increments per request; unreachable.
- A dropped response skips status/online updates, but only when a newer one already did them.

## Findings (non-blocking)
1. Follow-up (P2, real pre-existing bug, not this task): `poll()` always ends with `setTimeout(poll, ...)` in `finally`. `postHandOverJson` (start hand-over) and `stopHandOverAgent` also call `poll()`, so every hand-over start or stop adds one more permanent poll chain. Poll rate grows per action. Suggest a task: schedule the timer in one place (single timer id, clear before set) and let actions call a non-scheduling refresh. The new sequence skip keeps results correct meanwhile.
2. Low: `stopHandOverAgent` does not render after `rememberStoppedListener` (only `poll()` renders). If that poll throws, the button stays until the next tick. Acceptable.
