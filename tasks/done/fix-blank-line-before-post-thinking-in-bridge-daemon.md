---
ui_principle: Consistency
adr: []
findings: []
severity: low
---

# Add the missing blank line before _post_thinking in the bridge daemon

## Problem
In `scripts/bridges/daemon.py` the blank line between `_instructions_prefix` (`return block, signature`) and `def _post_thinking` is missing (a merge artifact). Found in code review 3 of edit-agent-instructions-in-the-ui.

## Acceptance criteria
- [ ] One blank line separates the two methods; no other change.

## Test plan
- `scripts/bridges` tests pass.

## Implementation
- `scripts/bridges/daemon.py`: one blank line added between `_instructions_prefix` and `_post_thinking`. No other change.
- Tests: `.venv/bin/python -m pytest -q scripts/bridges` passes (see the final run). No new test: a whitespace-only change has no behaviour to assert.
- Open questions: none. Limits: none.

## Review
Round 1: feature APPROVED, code APPROVED. Reports (batch-level, shared by the 5 tasks of `bridge-hand-over-hardening`): `tasks/done/bridge-hand-over-hardening/reviews/` (review-feature-1.md, review-code-1.md). UI N/A (no markup change).
Findings: none (whitespace only).
Outcome: merged.
