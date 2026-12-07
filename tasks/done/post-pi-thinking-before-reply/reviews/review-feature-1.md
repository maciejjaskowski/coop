# Feature review 1 - post-pi-thinking-before-reply (3088bfd)

Verdict: CHANGES REQUESTED

## Checks done
- `scripts/bridges`: 94 passed. `scripts`: 114 passed (sandbox off).
- Mutation check on a `git archive` copy in $TMPDIR with `pi_rpc.py`, `base.py`, `daemon.py` reverted to the parent: 5 failed. Failing: the three `test_adr_0047_*` tests, the daemon order test, and `test_send_logs_durations_and_spawn_flag` (the last one fails because the parent `send()` has no `post_thinking`; it is a side effect of the copy, not a defect).
- Behavior: thinking goes to `post_thinking` at `toolcall_end` of a reply call, before `tool_execution_start`. Later thinking is dropped (max one thinking reply). No reply call: `thinking_handed_over` stays False, old order kept. All three acceptance criteria met.

## Findings
1. (medium) `post_thinking` runs inside the pi read loop in `_collect_reply`. If `hub.reply(..., kind="thinking")` raises (hub HTTP error), the exception leaves `send()` mid-turn. It is not `BridgeCrashed`, so the session is not paused and pi's remaining events stay unread in stdout, so they would be mixed into the next turn. Before the change, a hub error happened after the turn was fully read. Catch and log the error in the daemon callback (or in `pi_rpc`), then continue the turn. Add a test.
2. (low) The mutation check shows `test_adr_0047_thinking_stays_in_the_reply_when_pi_makes_no_reply_call` fails on the parent only through a `TypeError` on the new kwarg, not on behavior. It is still a valid regression guard, but add an assertion through the daemon (thinking reply then final reply, in that order, with no own reply) to cover "no-reply-call turns keep old order" end to end. `test_daemon.py` has no such order assertion in this commit.
3. (low) Fallback path: if Pi emits no `toolcall_end` for its reply call, `reply.thinking` is still posted after Pi's reply in `daemon.py` (`posted_own_reply` branch). This is the old order, so it is acceptable, but the ADR amendment does not say so. Add one sentence.
4. (info) ADR 0047 header still says `Status: Accepted` with an amendment Proposed. This is consistent with the user's note; the human must accept the amendment.
