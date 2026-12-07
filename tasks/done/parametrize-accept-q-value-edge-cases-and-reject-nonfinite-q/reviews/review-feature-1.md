# Feature review, round 1: APPROVED

1. AC1 parametrized test covers q=0, 0.0, missing, unparsable, inf, nan, above 1: met (19 cases, one test).
2. AC2 non-finite q not accepted: met. Mutation (drop isfinite check in a git archive copy) fails exactly `text/html;q=inf`.
3. AC3 decide and document `*/*` and `text/*`: met. Decision: not HTML. Pre-change `accepts_html` matched only `text/html` (upgrade code), so behaviour is UNCHANGED. Test cases pin it. Documented in agents/coop-api.md.
4. Behaviour delta vs upgrade: only `q=inf` (was accepted, now refused). Requested by the task. `-inf`, `nan`, negative stay refused.
5. Tests: new file 19 passed. Full backend (ignore tests/ui): 438 passed, 7 failed in tests/test_token_usage.py. Same 7 fail on upgrade (PermissionError, sandbox socket bind). Not a regression.
