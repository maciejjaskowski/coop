# Code review 1: shorten-search-box-placeholder-at-xl-with-long-title (c854052)

Verdict: APPROVED

Checks
- No new code comments; v89 note is template version history (allowed).
- Test constants are named. Docs (coop-api.md, architecture.md) need no change.
- New keys search.placeholder and search.label exist in en and pl. Test file name matches ADR 0054. Template version 89 = max+1.

Findings (non-blocking)
1. Static HTML keeps literal placeholder="Search (/)" and aria-label="Search this thread", which duplicate the catalog. ADR 0054 says no literal string stays in code. Fine as pre-JS fallback, but can drift; consider a test that they agree.
2. LONG_TITLE uses a bare "* 3" in the test; name the factor.
3. No test that en and pl catalogs have the same keys (ADR 0054 consequence); track separately.
