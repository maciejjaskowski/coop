---
ui_principle: No lost communication
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
---

# Test that a hand-over turn without owner instructions adds no block

## Problem
No test covers a hand-over turn when the owner has no agent instructions.

## Evidence
- Reviews of `give-hand-over-turn-the-owner-agent-instructions`, reports in `tasks/done/give-hand-over-turn-the-owner-agent-instructions/reviews/`.

## Acceptance criteria
- [ ] The hand-over prompt has no `<agent_instructions>` block when the owner set none.

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation
- `scripts/bridges/test_daemon.py::test_0056_hand_over_turn_without_owner_instructions_adds_no_block`: the owner sets no agent instructions, a hand-over request arrives, the message sent to the bridge has no `<agent_instructions>` block and still carries the hand-over id.
- No product code changed; the behaviour already held.
- Tests: `.venv/bin/python -m pytest -q scripts/bridges`. Mutation (on a `git archive` copy, twice): `_instructions_prefix` without the "already sent" signature check makes the test fail (a cleared-instructions block is added).
- Open questions: none. Limits: covers the never-set case, not "set, then cleared" (the existing cleared-body tests cover that).

## Review
Round 1: feature APPROVED, code APPROVED. Reports (batch-level, shared by the 5 tasks of `bridge-hand-over-hardening`): `tasks/done/bridge-hand-over-hardening/reviews/` (review-feature-1.md, review-code-1.md). UI N/A (no markup change).
Findings: none. Mutants killed: 2.
Outcome: merged.
