---
ui_principle: No surprises
adr: []
findings: []
severity: low
---

# Tidy public URL prefix nits

## Problem
Three small leftovers from the review of fix-onboarding-base-url-behind-path-prefix-proxy. The `X-Forwarded-Prefix` value has no length cap. `hand_over.py` imports `public_url` before `models`, which breaks alphabetical order. One line in `agents/coop-api.md` is too long.

## Evidence
- Code review of fix-onboarding-base-url-behind-path-prefix-proxy (non-blocking).

## Acceptance criteria
- [ ] `public_url.path_prefix` ignores a value longer than a fixed cap, with a test.
- [ ] Imports in `src/interactive_docs/hand_over.py` are in alphabetical order.
- [ ] No overlong line remains in the `X-Forwarded-Prefix` text of `agents/coop-api.md`.

## Test plan
- Unit test in tests/test_0056_hand_over_to_a_fresh_agent.py: a prefix over the cap gives a plain base URL.

## Implementation
- New config section `public_url.max_prefix_length` (config.yaml, default 200, `PublicUrlConfig` in storage.py, `storage.PUBLIC_URL`, env `INTERACTIVE_DOCS_PUBLIC_URL_MAX_PREFIX_LENGTH`, must be >= 1). `public_url.path_prefix` ignores a longer header value. tach.toml: public_url depends on storage.
- hand_over.py imports sorted; the X-Forwarded-Prefix text in agents/coop-api.md wrapped and the cap documented there and in agents/architecture.md.
- Tests (ADR 0056): over-cap prefix ignored for onboarding (at cap-1 still used) and agents.md; out-of-range env values fail at config load.
- Mutation (twice): cap check disabled: 2 fail; `ge=1` removed: 2 fail.
- Run: pytest 548 passed; scripts and bridges 151 passed; tach ok.
- Open question: the cap counts the raw header, so 200 characters of segments plus slashes.

## Review
Round 1: feature APPROVED, code APPROVED (UI N/A, no template change). Outcome: APPROVED. Non-blocking nit: `max_prefix_length` has only `ge=1`, no upper bound; filed in tidy-path-prefix-test-nits.
Reviews: tasks/done/path-prefix-test-hardening/reviews/ (review-feature-1.md, review-code-1.md).
