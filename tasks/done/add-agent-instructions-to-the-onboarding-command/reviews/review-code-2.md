# Code re-review 2: add-agent-instructions-to-the-onboarding-command

Verdict: APPROVED

Scope: rework commit 425f918 (on 37e9dda).

1. Round 1 finding (hardcoded literal) is fixed. hand_over.py imports `agent_instructions` through its module surface and uses `agent_instructions.CONTROL_LINE_TYPE` (public name, no private use). Command text is unchanged for the real value.
2. tach.toml: hand_over `depends_on` gains only `interactive_docs.agent_instructions`. That module depends only on storage, so there is no cycle. `tach check`: all modules validated.
3. Test asserts via `agent_instructions.CONTROL_LINE_TYPE`.
4. Mutation (git archive copy, each mutant run twice):
   - hardcode literal only: passes (equivalent mutant, same text; expected).
   - change constant only: passes (command follows the constant by design).
   - hardcode literal AND change constant: test fails (2/2). Guard works.
   - rename route to /api/onboardingX: test fails (2/2).
5. Suites: tests (no ui) 502 passed; scripts 149 passed; scripts/bridges 110 passed (run outside sandbox).
