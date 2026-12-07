---
ui_principle: No surprises
adr: []
findings: []
severity: low
priority: P2
---

# Add changelog entries for template versions 40 and 41

## Problem
The header changelog in `_template/doc.html` has no entries for v40 and v41 (feature review 1, finding 3 of test-and-doc-tidy).

## Acceptance criteria
- [ ] The header comment has an accurate entry for v40 and one for v41, found through git history.
- [ ] `FIRST_VERSION_WITH_A_COMPLETE_CHANGELOG` in `tests/test_template_version_tagging.py` is lowered to 40 (or the lowest version with an entry).

## Test plan
Run `tests/test_template_version_tagging.py`; remove one new entry and confirm the test fails.

## Implementation
Changed: _template/doc.html header comment gains v40 (commit e039d84: per-section render error isolation) and v41 (commit 367174a: raw-text tag balance fallback in renderMarkdown); template version number NOT bumped (comment-only edit). FIRST_VERSION_WITH_A_COMPLETE_CHANGELOG lowered 42 -> 40. Tests: tests/test_template_version_tagging.py and the wrap test (9 passed). Mutation (twice): renaming the v41 entry so it no longer matches -> 1 failed. Open: none. Limits: entry wording is my summary of the two commits.

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (no markup change). Reports in `tasks/done/docs-and-guards/reviews/`.
Outcome: APPROVED in round 1 (batch `docs-and-guards`, 8 tasks). Low non-blocking nits: ADR 0052 status line clumsy; favicon regex also strips archive.html; documented_versions counts a prose line `vNN lowercase` after a period-ended line; speculative 'owner may choose other numbers' line in dev-practices; CHANGELOG_ENTRY_PATTERN hardcodes 5 spaces; UI test repeats #doc-frame instead of FRAME; scroll-save test proves only the configured delay; tall_section has an unused argument.
Merge: `upgrade` merged into the branch; CSV regenerated.
Follow-ups: fix-adr-0052-status-line-wording, make-changelog-entry-pattern-indent-not-hardcoded, use-frame-constant-in-ui-config-scroll-delays-test.
