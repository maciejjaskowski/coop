---
ui_principle: Documentation
adr: []
findings: []
severity: low
priority: P2
---

# Fix architecture entry 52 comma splice and narrow adr 0052 accepted status to exclude thread switch amendment

## Problem
`agents/architecture.md` entry 52 has a comma splice. The ADR 0052 header says Accepted and Implemented, which a reader can take as covering the Thread switch amendment (still Proposed).

## Evidence
- Reviews of mark-0052-thread-switch-amendment-proposed-in-adr-header-and-architecture, non-blocking findings. ADRs stay Proposed for the amendment; only the human sets Accepted.

## Acceptance criteria
- [ ] Entry 52 reads clearly, for example with `thread-switch amendment Proposed` as a separate clause.
- [ ] The ADR 0052 header says Accepted, Implemented, except the Thread switch amendment (Proposed).
- [ ] The wording is the same in the ADR and in architecture.md.

## Test plan
- Run the affected test file alone; backend `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`.

## Implementation
Changed: ADR 0052 header now says 'Accepted, Implemented, except the Thread switch amendment (Proposed)'; architecture.md entry 52 uses the same phrase and the comma splice is split into clauses. No ADR set to Accepted. Tests: backend suite (634 passed). Open: none. Limits: wording only.

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (no markup change). Reports in `tasks/done/docs-and-guards/reviews/`.
Outcome: APPROVED in round 1 (batch `docs-and-guards`, 8 tasks). Low non-blocking nits: ADR 0052 status line clumsy; favicon regex also strips archive.html; documented_versions counts a prose line `vNN lowercase` after a period-ended line; speculative 'owner may choose other numbers' line in dev-practices; CHANGELOG_ENTRY_PATTERN hardcodes 5 spaces; UI test repeats #doc-frame instead of FRAME; scroll-save test proves only the configured delay; tall_section has an unused argument.
Merge: `upgrade` merged into the branch; CSV regenerated.
Follow-ups: fix-adr-0052-status-line-wording, make-changelog-entry-pattern-indent-not-hardcoded, use-frame-constant-in-ui-config-scroll-delays-test.
