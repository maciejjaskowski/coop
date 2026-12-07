---
ui_principle: No surprises
adr: []
findings: []
severity: low
---

# Harden the markup-prefix test in the hostile path prefix tests

## Problem
The markup-prefix test in `tests/ui/test_hostile_path_prefix.py` is a regression guard only. It does not assert the percent-encoded `PATH_PREFIX`, and its `FOREIGN_HOST` assertion is vacuous (the markup prefix never names a foreign host). Found in the review of collapse-leading-slashes-in-path-prefix-and-test-hostile-prefix (non-blocking nit).

## Acceptance criteria
- [ ] The markup-prefix test asserts the encoded `PATH_PREFIX` value.
- [ ] The vacuous `FOREIGN_HOST` assertion is removed from that test.

## Test plan
- Run `tests/ui/test_hostile_path_prefix.py` alone.

## Implementation
- The markup-prefix test now asserts `PATH_PREFIX == "/%22%3E%3Cimg%20src=x%20onerror=alert(1)%3E"` and no longer has the vacuous `FOREIGN_HOST` assertion.
- Mutation (twice): `decodeURI(location.pathname)` in all three pages: 3 of 3 fail.
- Limit: the expected value is the Chromium encoding; other browsers may encode differently.

## Review
Round 1: feature APPROVED, code APPROVED, no findings. Outcome: APPROVED.
Reviews: tasks/done/path-prefix-test-hardening/reviews/ (review-feature-1.md, review-code-1.md).
