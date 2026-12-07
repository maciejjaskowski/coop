# Code review 1: test-and-doc-tidy

Verdict: APPROVED

Checked against agents/REVIEW_CODE.md. No product code changed (tests, script tests, docs, template header comment only). `tach check` OK; runs and mutations as in review-feature-1.md.

- Comments in code: none added in Python. The template header comment is the existing changelog. OK.
- Magic constants: new tests name `MAX_MARKDOWN_LINE_LENGTH = 85`, `MAX_TEMPLATE_HISTORY_LINE_LENGTH = 100`, `FIRST_VERSION_WITH_A_COMPLETE_CHANGELOG = 42`, `HEADER_END`, `LOOKALIKE_RUNS`. Names are good. The justification for 85 and 100 ("follow the neighbours") is only in the task file. See finding 1.
- ADR-numbered test names: `test_0017_sent_comment_documentation_is_wrapped.py` and `test_adr_0017_...` OK; the renamed timing test carries 0044 (see feature review finding 1).
- agents/architecture.md flags: the max_prefix_length note matches `PublicUrlConfig`. agents/coop-api.md not affected.
- No unrelated changes: every file maps to one of the six tasks. Task files moved todo to review with `## Implementation`. `tasks/prioritized.csv` stale (known).

## Findings (all low, none blocking)
1. The 85/100 limits are not tied to a rule in a doc. A one-line rationale in agents/dev-practices.md would help.
2. `UNARCHIVE_ROUTE = ARCHIVE_ROUTE` is a same-value alias, the pattern the sibling task removed (`PAGE_BACKGROUND_CHANNEL`). Here the task asked for it, so acceptable.
3. `tests/test_0017_sent_comment_documentation_is_wrapped.py` finds passages by first-line prefix; a reworded first line raises StopIteration instead of a clear failure.
