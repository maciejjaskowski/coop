# Code review 1: add-agent-instructions-to-the-onboarding-command (commit 37e9dda)

Verdict: CHANGES REQUESTED (one low finding)

1. (low) hand_over.py:129 hardcodes the literal "agent_instructions_changed" although `CONTROL_LINE_TYPE` exists in agent_instructions.py:22. Reuse it (public name, not private; run `tach check` after, check the module dependency is allowed). The test may keep the literal. No route-string constant exists (other routes in the file are literal too), so the route literal is acceptable.
2. OK: no comments added. Test name `test_adr_0056_onboarding_command_tells_the_agent_to_read_the_agent_instructions` is in test_0056_hand_over_to_a_fresh_agent.py (matches ADR 0056).
3. OK: agents/coop-api.md in sync. No architecture.md flag affected.
4. OK: no private cross-module imports added.
5. Mutations (twice each): route rename and wording drop both make the test fail.
6. Runs: tach check OK; scripts/bridges 110 passed; backend and scripts failures are sandbox-only (token_usage PermissionError, free_port bind).
