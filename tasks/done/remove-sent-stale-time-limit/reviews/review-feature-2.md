# Feature review 2: remove-sent-stale-time-limit (commits 2ae1f0e, 90f9354)

Verdict: APPROVED

## Checks
- Human decision (sent comments hang forever, no time limit): met. No stale state, no timer, no `sentAt`, no `sent_stale_after_ms`; verified by `rg` (remaining hits: v81 and v101 history blocks, ADR text, tests asserting absence). Old stored entry (`sentAt` = 1 ms after epoch) loads as `sent` with no buttons (real Chrome, 4 runs).
- Acceptance criteria: all 7 met. New wording "sent, waiting for the agent to read it" is in template, ADR 0017 (bullet and amendment), ui-inventory, CONTEXT.md and the task file. `sending`/`failed`, "retry now", "copy text" unchanged (failed entry still shows both).
- ADR 0017 amendment stays "Proposed, pending human acceptance". Good.
- Round-1 feature finding 1 (entry that never lands has no exit): still true, accepted by the owner decision; no change.
- Tests: backend 448 passed, scripts 111 passed, tests/ui/test_0017_sent_comment_has_no_time_limit.py 6 passed, tests/ui/test_0017_offline_outbox.py 2 passed.
- Pre-existing failure: tests/ui/test_0051_server_generated_ids_in_handlers.py::test_hostile_pending_id_copies_and_retries_without_running_script fails on a `git archive` of the parent 1411db4 too (1 failed, 2 passed) and on this branch (same result). Not caused by this task, not a blocker.

## Findings
1. (nit) CONTEXT.md line for "Optimistic (pending) echo" is now one overlong line; wrap it.
