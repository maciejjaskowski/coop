# Feature review 1 - fix-flaky-slow-docs-pi-reply-test (0e0b820)

Verdict: CHANGES REQUESTED

## Checks
- Sleeps are gone. The blocked send waits on an Event. The fast reply is awaited with a bounded poll. Good.
- Full suite: 359 passed, 1 skipped.
- New test under CPU load: 20/20 pass with 8 burners, and 20/20 with 36 burners (12 CPUs).
- Old test on `upgrade`: also 20/20 pass with 8 burners and with 36 burners. I could not reproduce the old flake. The "after" proof is real, but it proves little (no failing "before").
- Mutation (lock around `bridge.send` in a `git archive` copy, global `threading.Lock`): the new test FAILED 8 of 10 runs and PASSED 2 of 10. First 3 runs: pass, fail, pass. The implementer reported 3/3 fail. That is luck.

## Findings
1. Acceptance criterion 3 is not met: "a worker that blocks on another doc's reply still fails the test every time". The mutant passes about 20% of runs. Cause: both comments are posted at once. If the fast doc's worker takes the lock first, its reply lands, and the test passes. Fix: post the fast doc's comment only after `blocked_send_started` is set, so the blocked doc always holds the lock first. Then re-run the mutation 10 times and report 10/10.
2. On mutation failure the test waits the full 10 s before it fails (first wait inside `_wait_until`). Acceptable, but fix 1 does not change it. Optional: use a shorter bound for the "fast reply" wait (the fast doc needs ms, not 10 s).
3. Evidence gap: the old flake was not reproduced (also not by me). Say so in `## Implementation`. The root cause (0.24 s wait vs 0.3 s sleep, a 60 ms margin) is clear from the code, so this is a note, not a blocker.
