---
ui_principle: No surprises
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
priority: P3
---

# Read the poll interval from config in the poll-chain test

## Problem
`tests/ui/test_0056_hand_over_actions_keep_one_poll_chain.py` hard-codes `POLL_INTERVAL_MS = 2500`. This repeats the value of `ui.poll_ms`, so the test can drift from the config.

## Evidence
Code review of stop-multiplying-poll-chains-from-hand-over-actions.

## Acceptance criteria
- [ ] The test reads the poll interval from the config (`ui.poll_ms`) and has no hard-coded copy.
- [ ] The test still fails without the poll-chain fix.

## Test plan
- Run the UI test file; change `ui.poll_ms` and check the window size follows.

## Notes
- Non-blocking follow-up.
