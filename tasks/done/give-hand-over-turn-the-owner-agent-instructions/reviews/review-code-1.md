# Code review 1: give-hand-over-turn-the-owner-agent-instructions

Verdict: APPROVED

## Checks
- No new comments, no new constants or magic values; the change is 4 lines reusing `_instructions_prefix`.
- Test names carry the ADR number (`test_0056_...`) and live in the ADR-0056 area of test_daemon.py.
- No cross-module private imports added. tach check OK.
- Style note: the record-after-send block duplicates `_handle_comment` (`if prefix: ... = signature`); two short sites, acceptable.

## Mutation checks (git archive copy in a unique dir, each run twice)
- Drop the prefix: killed by `test_0056_hand_over_turn_carries_the_owner_agent_instructions` (2/2).
- Never record the signature: killed by `..._are_not_repeated_with_the_next_comment` (2/2).
- Clear the signature on success: killed by the same test (2/2).
- Record before send: SURVIVED (2/2). The crash handler clears the signature anyway, so the result is equivalent for crashes; it differs only for a non-crash exception raised by `send`, which the bridges do not use. Treated as an equivalent mutant.

## Findings
1. (low, optional) Same as feature finding 1: add a hand-over test without instructions asserting the sent text equals the bare prompt. Not blocking.
