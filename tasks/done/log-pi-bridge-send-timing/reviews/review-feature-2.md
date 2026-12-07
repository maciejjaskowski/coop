# Feature review 2: log-pi-bridge-send-timing (HEAD 21d4db0)

Verdict: APPROVED

21d4db0 changes only the task file; code is unchanged since e7658dc (round 1: criterion 1 met, tests 51 passed).

## Criterion 2 check
- Code verified in scripts/bridges/pi_rpc.py: `send()` does `with self._lock:` (line 215) and creates `_SendTimings` on the next line (217), inside the lock. The lock stays held through session start, `_send_locked`, and the `finally` that logs, so it spans the whole send including provider/tool time. One lock is shared by all docs. So the claim is true: the logged `total` excludes time spent waiting for the lock, and sends for different docs are serialized.
- The reproduction is honest: it states the single-send 85-90 s was NOT reproduced (max 20 s single send, with tool use on a 40-section doc), gives per-attempt numbers, and gives burst numbers (6 sends of 7.7-12.1 s each, replies landing at 10..56 s), which match serialization behind the lock.
- The cause is labelled "consistent with", and explicitly "not verified against the original 8123 session" (its log has no timing). That is the correct strength of claim; I accept it. It is not presented as confirmed.
- The follow-up (log lock wait; consider per-doc parallelism) is correctly left out of scope. Recommendation to the orchestrator: create a follow-up task for lock-wait logging, since the new line cannot show queue delay.

No live rerun done; the code and numbers are coherent.

No code edited, nothing staged or committed.
