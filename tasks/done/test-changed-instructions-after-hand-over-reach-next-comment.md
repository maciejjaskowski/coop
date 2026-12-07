---
ui_principle: No lost communication
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
---

# Test that changed instructions after a hand-over reach the next comment

## Problem
No test covers the owner changing agent instructions after a hand-over turn.

## Evidence
- Reviews of `give-hand-over-turn-the-owner-agent-instructions`, reports in `tasks/done/give-hand-over-turn-the-owner-agent-instructions/reviews/`.

## Acceptance criteria
- [ ] After a hand-over turn, changed owner instructions appear in the next comment turn.

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation
- `scripts/bridges/test_daemon.py::test_0056_instructions_changed_after_the_hand_over_turn_reach_the_next_comment`: rule A is sent with the hand-over turn, the owner then replaces it with rule B, and the next comment's message carries rule B and ends with the comment text.
- No product code changed; the behaviour already held.
- Tests: `.venv/bin/python -m pytest -q scripts/bridges`. Mutation (on a `git archive` copy, twice): `_instructions_prefix` returning nothing once any signature was sent makes the test fail.
- Open questions: none. Limits: one change (A to B); clearing after a hand-over is not covered here.

## Review
Round 1: feature APPROVED, code APPROVED. Reports (batch-level, shared by the 5 tasks of `bridge-hand-over-hardening`): `tasks/done/bridge-hand-over-hardening/reviews/` (review-feature-1.md, review-code-1.md). UI N/A (no markup change).
Findings: none. Mutants killed: 2.
Outcome: merged.
