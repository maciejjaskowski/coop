---
ui_principle: No lost communication
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
---

# Add the agent instructions endpoint to the onboarding command

## Problem
The command from `GET /api/onboarding` names `/api/instructions` and `/api/agents.md`, but not `GET /api/agent-instructions?doc=<slug>`. A fresh agent started with the command does not know that the owner may have written rules for it. Found in the follow-up of edit-agent-instructions-in-the-ui and hand-over-thread-to-a-fresh-agent.

## Acceptance criteria
- [ ] The onboarding command tells the agent to read `GET /api/agent-instructions?doc=<slug>` at start and after each `agent_instructions_changed` line.
- [ ] `agents/coop-api.md` describes the new text.

## Test plan
- Backend test on the onboarding answer (`tests/test_0056_hand_over_to_a_fresh_agent.py`).

## Implementation
- `get_onboarding` (src/interactive_docs/hand_over.py) now tells the agent to read `GET <base>/api/agent-instructions?doc=<slug>` at start and after each `agent_instructions_changed` line.
- `agents/coop-api.md` describes the new text.
- Test: `test_adr_0056_onboarding_command_tells_the_agent_to_read_the_agent_instructions`; mutation (route renamed) makes it fail.
- Tests run: pytest backend 502 passed, scripts 149, scripts/bridges 110, tach check OK.
- Open questions: none. Limitations: text only; no check that the agent follows it.

### Rework round 1
- `hand_over.py` now builds the command text from `agent_instructions.CONTROL_LINE_TYPE`; `tach.toml` declares the new dependency; the test asserts via the constant.
- Mutation: changing the constant in a `git archive` copy keeps the test green (text follows); re-hardcoding the string with a changed constant fails the test.
- Tests: backend 502, scripts 149, scripts/bridges 110, tach check OK.

## Review
Round 1: feature APPROVED, code CHANGES REQUESTED (1 low: hardcoded `agent_instructions_changed` literal instead of `CONTROL_LINE_TYPE`); UI N/A (no markup change). Mutation proof: renaming the route or dropping the wording makes the new test fail.
Round 2 (commit 425f918): feature APPROVED (regression only), code APPROVED. The command text now uses `agent_instructions.CONTROL_LINE_TYPE`; `tach.toml` allows the dependency; mutation (literal hardcoded and constant changed) fails the test. Reports in `tasks/done/add-agent-instructions-to-the-onboarding-command/reviews/`.
No follow-ups.
Outcome: merged.
