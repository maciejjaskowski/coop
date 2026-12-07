---
ui_principle: No surprises
adr: []
findings: []
severity: low
priority: P2
---

# Accept only real header entry lines in the changelog test

## Problem
The changelog test accepts any header line starting `vNN`, so a wrapped prose line that starts with `vNN ` could mask a missing entry (feature review 1, finding 2).

## Acceptance criteria
- [ ] The test counts only lines that match the real entry format of the header.
- [ ] A wrapped prose line starting with `vNN ` does not count as an entry.

## Test plan
Run `tests/test_template_version_tagging.py`; add a prose line starting with a version number in place of a removed entry and confirm the test fails.

## Implementation
Changed: tests/test_template_version_tagging.py: new documented_versions() counts a header line only if it matches 5 spaces + vNN + ( or lowercase word, AND the previous line ends with a period (or it is the first line). Verified against the real header: every real entry (v12..v117) passes; the two existing false hits (v9's... and the wrapped 'v18 ToC panel' line) are rejected. Two unit tests with synthetic headers (wrapped prose starting with a version is ignored; consecutive entries counted). Tests: tests/test_template_version_tagging.py 7 passed. Mutation (each twice): dropping the paragraph-start rule -> 1 failed; moving the v41 entry head into a wrapped prose line in a template copy -> 1 failed. Open: none. Limits: a prose line that starts with 'vNN lowercase' right after a line ending with a period would still count.

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (no markup change). Reports in `tasks/done/docs-and-guards/reviews/`.
Outcome: APPROVED in round 1 (batch `docs-and-guards`, 8 tasks). Low non-blocking nits: ADR 0052 status line clumsy; favicon regex also strips archive.html; documented_versions counts a prose line `vNN lowercase` after a period-ended line; speculative 'owner may choose other numbers' line in dev-practices; CHANGELOG_ENTRY_PATTERN hardcodes 5 spaces; UI test repeats #doc-frame instead of FRAME; scroll-save test proves only the configured delay; tall_section has an unused argument.
Merge: `upgrade` merged into the branch; CSV regenerated.
Follow-ups: fix-adr-0052-status-line-wording, make-changelog-entry-pattern-indent-not-hardcoded, use-frame-constant-in-ui-config-scroll-delays-test.
