# Code review, round 1: name-column-max-width-literal (commit 7be6133)

Checked against `agents/REVIEW_CODE.md`.

1. Comments in new code: none added. The implementer left out the one-line comment the acceptance criteria asked for. This is correct per `agents/REVIEW_CODE.md` ("a comment means the symbol naming must be improved"). The name `COLUMN_MAX_WIDTH` states the meaning. The task criterion conflicts with the rule; the rule wins. Orchestrator: amend the criterion in the done file. (Older comments above `COLUMN_WIDTH_SPEC` pre-date this diff.)
2. Naming: `COLUMN_MAX_WIDTH` is acceptable. It caps the min-width floor at the columns-row width. CONTEXT.md has no term for it; no new term needed. Optional: `COLUMN_MIN_WIDTH_CAP` is more exact; non-blocking.
3. Magic constants: `100%` is a CSS value, not configurable via config.yaml. A named constant is the right fix. PASS.
4. `agents/ui-inventory.md` lines 495-496 say `min(<floor>, 100%)`. This describes the rendered style and is still true. Non-blocking: add "(`COLUMN_MAX_WIDTH`)" there so the doc names the symbol. `agents/coop-api.md` and `agents/architecture.md` flags: no API or flag change; in sync.
5. Changelog: header line `v72 names the "100%" ...` sits above v71 (newest first) and matches version header 72. `tests/test_template_version_tagging.py` passes in the full run. The merge agent renumbers if `upgrade` moves past 71.
6. Test file names vs ADR: no new tests. N/A.
7. Bookkeeping: file moved to `tasks/review/`, removed from `prioritized.csv`, `## Implementation` present, preamble ok.

Verdict: APPROVED
