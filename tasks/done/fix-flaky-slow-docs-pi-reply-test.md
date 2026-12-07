---
ui_principle: Test quality
adr: [adr/0044-pi-rpc-bridge-redispatch.md]
findings: []
severity: medium
---

# Fix the flaky slow-docs Pi reply test

## Problem
`scripts/bridges/test_daemon.py::test_a_slow_docs_pi_reply_does_not_block_another_docs_reply` fails under machine load: it passed 1 of 3 isolated reruns in the review of `harden-private-use-guard-test`. The failure is unrelated to the changes under review. A flaky test in `scripts/` blocks merges and trains people to ignore red.

## Acceptance criteria
- [ ] The test does not depend on wall-clock timing: it uses events or a bounded wait with a clear failure message.
- [ ] 20 runs under load (for example, with a parallel CPU burner) all pass.
- [ ] Mutation: a worker that blocks on another doc's reply still fails the test every time.

## Test plan
- Run the test 20 times, alone and with the full `scripts/` suite in parallel.

## Implementation
- Replaced `_SlowForOneDocBridge` (sleep 0.3s, wait 0.24s) with `_BlockedForOneDocBridge`. The blocked doc's `send()` waits on an Event that the test sets in `finally`.
- The test waits for events (`blocked_send_started`, fast reply) with one bounded timeout, `SLOW_SEND_RELEASE_TIMEOUT_SECONDS`. No wall-clock race remains.
- Renamed the test with its ADR number (`test_adr_0044_...`). Removed the comments in this block.
- Tests: new test 20/20 passes with 8 CPU burners running. Full suite: 359 passed, 1 skipped.
- Mutation: a lock around `bridge.send` in `daemon.py` made the test fail 3/3 (reverted, not committed).
- Limitation: under the mutation the test fails after the 10s bound.

## Review
Round 1 (commit 0e0b820): feature CHANGES REQUESTED (mutation passed about 20% of runs because both comments were posted at once; criterion 3 not met), code CHANGES REQUESTED (one timeout constant `SLOW_SEND_RELEASE_TIMEOUT_SECONDS` used for three waits and named "slow" while the test says "blocked"), UI N/A (test-only change, no UI).
Round 2 (commit b5c47a1): feature APPROVED, code APPROVED, UI N/A. Fixes: the fast doc's comment is posted only after `blocked_send_started` is set; the constant is split into `BLOCKED_SEND_START_TIMEOUT_SECONDS`, `BLOCKED_SEND_MAX_HOLD_SECONDS`, `FAST_DOC_REPLY_TIMEOUT_SECONDS`. Reports in `tasks/done/fix-flaky-slow-docs-pi-reply-test/reviews/`.
Evidence: mutation (global lock around `bridge.send`) fails the ADR 0044 test 10/10 (round 1: 8/10); real tree passes 10/10; backend suite 359 passed. The original flake was not reproduced by implementer or reviewers; root cause is read from code (0.24 s wait vs 0.3 s sleep).
Notes: all three bounds are 10.0 s, so a mutant fails after 10 s (accepted).
