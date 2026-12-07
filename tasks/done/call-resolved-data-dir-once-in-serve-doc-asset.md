---
ui_principle: Clean slate
adr: []
findings: []
severity: low
priority: P2
---

# Call resolved_data_dir once in serve_doc_asset

## Problem
`serve_doc_asset` in `src/interactive_docs/routes_docs.py` calls `storage.resolved_data_dir()` twice (containment check and upload-path check). Each call resolves the path again.

## Evidence
- Code review of `page-loader-hardening` (see tasks/done/page-loader-hardening/reviews/).

## Acceptance criteria
- [ ] `serve_doc_asset` reads `storage.resolved_data_dir()` into one local variable and uses it in both places.

## Test plan
- Existing tests for asset containment and uploads stay green.

## Implementation
Changed: `serve_doc_asset` reads `storage.resolved_data_dir()` into local `data_dir` and uses it in both places. Tests: tests/test_attachment_endpoint.py, tests/test_sensitive_mode.py (30 passed). Open questions: none. Limits: no new test (pure refactor).

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (no markup change). Reports in `tasks/done/docs-and-guards/reviews/`.
Outcome: APPROVED in round 1 (batch `docs-and-guards`, 8 tasks). Low non-blocking nits: ADR 0052 status line clumsy; favicon regex also strips archive.html; documented_versions counts a prose line `vNN lowercase` after a period-ended line; speculative 'owner may choose other numbers' line in dev-practices; CHANGELOG_ENTRY_PATTERN hardcodes 5 spaces; UI test repeats #doc-frame instead of FRAME; scroll-save test proves only the configured delay; tall_section has an unused argument.
Merge: `upgrade` merged into the branch; CSV regenerated.
Follow-ups: fix-adr-0052-status-line-wording, make-changelog-entry-pattern-indent-not-hardcoded, use-frame-constant-in-ui-config-scroll-delays-test.
