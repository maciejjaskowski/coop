---
ui_principle: Documentation
adr: []
findings: []
severity: low
priority: P2
---

# Document the favicon prefix limit for archive-named segments

## Problem
A path prefix whose last segment is `archive`, `index.html` or `doc.html` is mis-stripped by the favicon head script: a hub root at `/team/archive/` gives `/team/favicon.ico` (404). The path is ambiguous with the archive page, so `location.pathname` alone cannot fix it. The same prefixes already break the absolute `/api/...` fetches.

## Evidence
Feature review 1 of prefix-aware-favicon-href, finding 1: `tasks/done/prefix-aware-favicon-href/reviews/review-feature-1.md`.

## Acceptance criteria
- [ ] `agents/ui-inventory.md` (favicon paragraph) and `agents/architecture.md` state this limit.
- [ ] The text names the prefixes that are affected.

## Test plan
- None (documentation only). Check that the text matches `tests/ui/test_favicon.py`.

## Notes
- Non-blocking follow-up from the batch 20 merge reviews.

## Implementation
Changed: agents/ui-inventory.md (favicon paragraph) and agents/architecture.md (config paragraph, favicon entry) state the limit and name the affected prefixes (`archive`, `index.html`, `doc.html`), matching PAGE_FILE_SUFFIX in index.html. Tests: none (documentation only); pre-commit hooks passed. Open questions: the regex also strips `archive.html` as a last segment; the task names only three prefixes, so I kept to those. Limits: none.

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (no markup change). Reports in `tasks/done/docs-and-guards/reviews/`.
Outcome: APPROVED in round 1 (batch `docs-and-guards`, 8 tasks). Low non-blocking nits: ADR 0052 status line clumsy; favicon regex also strips archive.html; documented_versions counts a prose line `vNN lowercase` after a period-ended line; speculative 'owner may choose other numbers' line in dev-practices; CHANGELOG_ENTRY_PATTERN hardcodes 5 spaces; UI test repeats #doc-frame instead of FRAME; scroll-save test proves only the configured delay; tall_section has an unused argument.
Merge: `upgrade` merged into the branch; CSV regenerated.
Follow-ups: fix-adr-0052-status-line-wording, make-changelog-entry-pattern-indent-not-hardcoded, use-frame-constant-in-ui-config-scroll-delays-test.
