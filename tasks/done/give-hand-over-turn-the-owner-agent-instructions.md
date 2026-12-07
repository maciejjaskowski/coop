---
ui_principle: No lost communication
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
---

# Give the hand-over turn the owner's agent instructions

## Problem
The pi turn that writes the hand-over note does not carry the owner's agent instructions block, so the note ignores the owner's custom instructions.

## Evidence
- Reviews of `support-hand-over-request-in-bridges` (feature 2 finding 1, code 2 finding 2), reports in `tasks/done/support-hand-over-request-in-bridges/reviews/`.

## Acceptance criteria
- [ ] The hand-over turn prompt includes the owner's agent instructions block, same as a comment turn.

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation
- `scripts/bridges/daemon.py`: `_produce_hand_over_note` now prepends the owner's `<agent_instructions>` block (via `_instructions_prefix`) to the hand-over prompt and records the signature after a successful send, so the next comment does not repeat it. A crash clears the signature as before.
- Tests (`scripts/bridges/test_daemon.py`): `test_0056_hand_over_turn_carries_the_owner_agent_instructions`, `test_0056_instructions_given_with_the_hand_over_turn_are_not_repeated_with_the_next_comment`. Both fail when the fix is removed (mutation-checked twice each).
- Run: pytest --ignore=tests/ui 501 passed; scripts 151 passed; scripts/bridges 112 passed; tach check OK.
- Open questions: none. Limitations: a failed (non-crash) hand-over turn still marks the block as sent, same as a comment turn.

## Review
Round 1: feature APPROVED, code APPROVED. UI N/A (no markup change). Reports in `tasks/done/give-hand-over-turn-the-owner-agent-instructions/reviews/`.
Mutation proof: 3 of 4 mutants killed; the survivor 'record signature before send' is equivalent because the crash handler clears the signature.
Limitation accepted: a failed non-crash hand-over turn counts the block as sent, same as comment turns.
Outcome: merged. Follow-ups: `test-hand-over-turn-without-owner-instructions-adds-no-block`, `test-changed-instructions-after-hand-over-reach-next-comment`.
