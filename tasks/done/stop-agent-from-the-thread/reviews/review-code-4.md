# Code review 4: stop-agent-from-the-thread (commit d1a6730), per agents/REVIEW_CODE.md

Verdict: CHANGES REQUESTED (tests only; feature code unchanged, UI stays APPROVED r3)

## Checks
- `FRAMES_TO_SETTLE` / `SETTLE_FRAMES_JS`: no comments, named constant, no magic numbers. OK.
- `test_stop_result_is_announced_in_polish`: correct (texts match the pl catalog, 500 route for agent-two). OK.
- HEAD: whole UI file 21 passed. Backend: 445 passed.

## Mutation check (git archive copy under $TMPDIR, `else stopButtonOf(agentId)?.focus()` -> `else {}`, confirmed in the copy)
- `test_focus_returns_to_the_same_button_after_each_failed_stop` FAILS only 1 time in 6 runs (`AssertionError: run 0 / assert 'BODY' == 'agent-one'`, the right assertion). 5 runs PASS. The mutation survives most of the time.
- `-k focus` (5 tests) passed 2 of 2 with the mutation.
- Cause: 3 animation frames (about 50 ms) are too short. Review 3 found that 300 ms made the mutated build fail reliably.

## Findings
1. MUST - Make the settle reliable. Wait a time in which the blur shows (for example `FOCUS_SETTLE_MS = 300` with `page.wait_for_timeout`), or poll so the focus must hold for a named duration. Re-run the mutation at least 5 times: the failed-stop test must fail every time; HEAD must pass 3 times in a row.
