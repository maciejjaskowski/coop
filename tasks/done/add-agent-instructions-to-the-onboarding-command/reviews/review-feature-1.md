# Feature review 1: add-agent-instructions-to-the-onboarding-command (commit 37e9dda)

Verdict: APPROVED

1. Route verified in src: `GET /api/agent-instructions` with `doc` query param exists (routes_agent_instructions.py:30). The text uses `?doc=<slug>`. OK.
2. Control line name verified: `CONTROL_LINE_TYPE = "agent_instructions_changed"` (agent_instructions.py:22). The text uses the same name. OK.
3. AC1 met: the command says to read the route "at start and again after each agent_instructions_changed line".
4. AC2 met: agents/coop-api.md (Onboarding section) describes the new text.
5. UI review N/A: git diff HEAD~1 shows no change in _template/ or markup.
6. Mutations (git archive copy, each run twice): route renamed -> test fails; `agent_instructions_changed` wording dropped -> test fails.
7. Runs: backend 495 passed, 7 failed (tests/test_token_usage.py, PermissionError from sandbox, unrelated to the diff); scripts 148 passed, 1 failed (test_free_port_prints_a_bindable_port, sandbox port bind); scripts/bridges 110 passed; tach check OK. Implementer reported all green outside the sandbox.
