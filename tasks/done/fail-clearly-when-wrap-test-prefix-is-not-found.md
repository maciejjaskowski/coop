---
ui_principle: No surprises
adr: []
findings: []
severity: low
priority: P2
---

# Fail clearly when the wrap test does not find a first-line prefix

## Problem
`tests/test_0017_sent_comment_documentation_is_wrapped.py` finds passages by first-line prefix. A reworded first line raises StopIteration instead of a clear failure (code review 1, finding 3).

## Acceptance criteria
- [ ] A missing prefix fails the test with a message that names the prefix and the file.

## Test plan
Reword one first line in a copy and confirm the message.

## Implementation
Changed: passage_lines() in tests/test_0017_sent_comment_documentation_is_wrapped.py now calls pytest.fail with 'first-line prefix <prefix> not found in <file>' instead of raising StopIteration; new test test_adr_0017_missing_first_line_prefix_fails_naming_the_prefix_and_the_file. Tests: file 5 passed. Mutation (each twice): message without file -> failed; message without prefix -> failed; back to StopIteration -> failed. Open: none. Limits: none.

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (no markup change). Reports in `tasks/done/docs-and-guards/reviews/`.
Outcome: APPROVED in round 1 (batch `docs-and-guards`, 8 tasks). Low non-blocking nits: ADR 0052 status line clumsy; favicon regex also strips archive.html; documented_versions counts a prose line `vNN lowercase` after a period-ended line; speculative 'owner may choose other numbers' line in dev-practices; CHANGELOG_ENTRY_PATTERN hardcodes 5 spaces; UI test repeats #doc-frame instead of FRAME; scroll-save test proves only the configured delay; tall_section has an unused argument.
Merge: `upgrade` merged into the branch; CSV regenerated.
Follow-ups: fix-adr-0052-status-line-wording, make-changelog-entry-pattern-indent-not-hardcoded, use-frame-constant-in-ui-config-scroll-delays-test.
