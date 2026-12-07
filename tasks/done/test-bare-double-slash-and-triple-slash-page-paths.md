---
ui_principle: No surprises
adr: []
findings: []
severity: low
---

# Test bare `//` and `///a` page paths

## Problem
`tests/ui/test_hostile_path_prefix.py` covers a page path `//evil.example/x` but not a bare `//` or `///a`. The collapse of leading slashes in `PATH_PREFIX` handles them, but nothing guards it. Found in the review of collapse-leading-slashes-in-path-prefix-and-test-hostile-prefix (non-blocking nit).

## Acceptance criteria
- [ ] A UI test serves each page at `//` and `///a` and asserts `PATH_PREFIX` has no leading double slash and no request goes to another origin.

## Test plan
- Run `tests/ui/test_hostile_path_prefix.py` alone.

## Implementation
- tests/ui/test_hostile_path_prefix.py: new parametrized test (3 pages x URL prefixes `//` and `///a`) behind the collapsing proxy; asserts `PATH_PREFIX` is `""` and `/a`, has no leading `//`, no dialog, and that every request host is loopback or a known CDN (`ALLOWED_HOSTS`).
- Mutation (twice): leading-slash collapse removed from index.html, archive.html, doc.html: 6 of 6 new tests fail (plus the existing double-slash test).
- Run: file 12 passed.
- Limit: CDN hosts (tailwind, jsdelivr) are allow-listed because the pages load them.

## Review
Round 1: feature APPROVED, code APPROVED with nits. Outcome: APPROVED. Nits filed in tidy-path-prefix-test-nits: CDN host literals, URL-building expression, try/finally could be a fixture.
Reviews: tasks/done/path-prefix-test-hardening/reviews/ (review-feature-1.md, review-code-1.md).
