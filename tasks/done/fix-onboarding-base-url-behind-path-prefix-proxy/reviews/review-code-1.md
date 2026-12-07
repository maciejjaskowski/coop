# Code review 1 - fix-onboarding-base-url-behind-path-prefix-proxy (612e17f)

Verdict: CHANGES REQUESTED

Checks: pytest tests (ignoring ui): 498 passed, 7 failed (all test_token_usage, sandbox noise). scripts + bridges: 150 passed, 1 failed (`test_free_port_prints_a_bindable_port`, bind, sandbox noise). `tach check`: ok.
Mutation (git archive copy in unique $TMPDIR dir, each run twice):
- return origin (drop prefix): 2 failed, both runs: killed.
- agents.md back to `request.base_url`: 1 failed, both runs: killed.
- always-append (`if True`): 1 failed, both runs: killed.

1. (medium) No validation or normalisation of `X-Forwarded-Prefix` (see review-feature-1.md finding 1). Only `strip().strip("/")`: inner `//`, spaces, `?`, `#`, `..`, `javascript:` pass through. Not consistent with the strictness of the page-side `PATH_PREFIX` hostile-path tests (`tests/ui/test_hostile_path_prefix.py`). No test for hostile values.
2. (low) Placement: `public_base_url` is a general helper but lives in `hand_over.py`, and `routes_docs.py` calls it as `hand_over.public_base_url`. Works and tach is ok, but a neutral place (e.g. a request/url helper module) would avoid `routes_docs` depending on the hand-over feature.
3. (low) Name: `FORWARDED_PREFIX_HEADER` is a constant, not config: acceptable (a protocol header name, not a tunable). No code comments added: ok.
4. Docs: coop-api.md and architecture.md updated and in sync. CONTEXT.md has no term for the forwarded prefix; add "path prefix" there if the term is not present (grep found none). tach.toml needs no change. Test names follow `test_0056_...`: ok.
