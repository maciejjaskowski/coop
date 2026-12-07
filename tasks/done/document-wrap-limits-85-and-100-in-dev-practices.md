---
ui_principle: No surprises
adr: []
findings: []
severity: low
priority: P2
---

# Document the 85 and 100 wrap limits in dev practices

## Problem
The limits `MAX_MARKDOWN_LINE_LENGTH = 85` and `MAX_TEMPLATE_HISTORY_LINE_LENGTH = 100` are justified only in a task file (code review 1, finding 1).

## Acceptance criteria
- [ ] `agents/dev-practices.md` has a one-line rationale for both limits.

## Test plan
Read the doc; check it matches the constants.

## Implementation
Changed: agents/dev-practices.md new section 'Line length of wrapped documentation' gives a one-line rationale for both limits (follow the wrapped neighbours; not project-wide), names both constants and their file. Rationale taken from the done task wrap-long-lines-from-remove-sent-stale-time-limit ('the limits follow the neighbours'). Tests: none (documentation only); hooks passed. Open: the owner may prefer other numbers (as noted in the done task). Limits: none.

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (no markup change). Reports in `tasks/done/docs-and-guards/reviews/`.
Outcome: APPROVED in round 1 (batch `docs-and-guards`, 8 tasks). Low non-blocking nits: ADR 0052 status line clumsy; favicon regex also strips archive.html; documented_versions counts a prose line `vNN lowercase` after a period-ended line; speculative 'owner may choose other numbers' line in dev-practices; CHANGELOG_ENTRY_PATTERN hardcodes 5 spaces; UI test repeats #doc-frame instead of FRAME; scroll-save test proves only the configured delay; tall_section has an unused argument.
Merge: `upgrade` merged into the branch; CSV regenerated.
Follow-ups: fix-adr-0052-status-line-wording, make-changelog-entry-pattern-indent-not-hardcoded, use-frame-constant-in-ui-config-scroll-delays-test.
