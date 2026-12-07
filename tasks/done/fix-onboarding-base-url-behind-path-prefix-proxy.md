---
ui_principle: No surprises
adr: []
findings: []
severity: medium
---

# Onboarding base URL behind a path-prefix proxy

## Problem
The onboarding text shows a base URL without the path prefix when the hub runs behind a path-prefix proxy, so the copied commands fail. Related to make-api-fetches-prefix-aware.

## Evidence
- [ ] Behind a prefix proxy, onboarding shows the prefixed base URL.
- [ ] Without a prefix the text is unchanged.

## Acceptance criteria
- Reported by the orchestrator.

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation
- New module `public_url.py`: `path_prefix(request)` accepts only `X-Forwarded-Prefix` values made of plain path segments (`A-Za-z0-9._~-`, not dot-only), collapses repeated slashes, and ignores any other value (plain base URL). `public_base_url(request)` adds it to the base URL. `hand_over.py` (onboarding) and `routes_docs.py` (`/api/agents.md`) import it; routes_docs no longer calls hand_over for it.
- Docs: coop-api.md, architecture.md, tach.toml (new module), CONTEXT.md term "Path prefix".
- Tests (ADR 0056): prefix in all onboarding URLs; no header unchanged; 10 hostile values ignored for onboarding and for agents.md; repeated slashes collapsed; agents.md address replacement behind a prefix.
- Mutation-checked on a git archive copy, each twice: validation removed (20 fail), dot-only check removed (4), slash collapse removed (6), agents.md ignoring the prefix (2).
- Run: pytest 532 passed; scripts and bridges 151 passed; tach ok. `upgrade` merged first.
- Open question: the proxy must send `X-Forwarded-Prefix`; not tested against a real proxy.
- Limitation: `/api/agents.md` only rewrites the base address; its relative paths are unchanged.

## Review
- Round 1: blocker on `X-Forwarded-Prefix` validation (unvalidated header value), missing `/api/agents.md` test, and related findings; all fixed.
- Round 2: feature review APPROVED, code review APPROVED. UI review not applicable (no markup change).
- Non-blocking notes filed as follow-up: tidy-public-url-prefix-nits.
