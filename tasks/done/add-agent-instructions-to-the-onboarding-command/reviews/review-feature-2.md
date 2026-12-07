# Feature re-review 2 (regression only): add-agent-instructions-to-the-onboarding-command

Verdict: APPROVED

1. The onboarding command still tells the agent to read GET /api/agent-instructions?doc=<doc> at start and after each `agent_instructions_changed` line. Rendered text is identical to round 1 for the real constant value.
2. No behaviour change elsewhere; unknown-doc 404 test still passes. Full suites green (502 / 149 / 110), `tach check` clean.
3. No new findings.
