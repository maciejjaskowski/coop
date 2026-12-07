---
ui_principle: No surprises
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
priority: P3
---

# Test that the hand-over stop remembers the stop only on a 2xx response

## Problem
A mutant of `stopHandOverAgent` that calls `onOk` (the remember step) on any response survives the tests. It is hard to observe, because the stop's own `poll()` drops the memory entry.

## Evidence
- Follow-up from the mutation review of make-hand-over-stop-use-the-stale-response-guard.

## Acceptance criteria
- [ ] A test observes that a non-2xx clear answer does not hide the agent through the memory; it fails for the mutant that remembers on any response. Find an observable way (for example hold the stop's own poll).

## Test plan
- A test per acceptance criterion; each fails without the fix.
