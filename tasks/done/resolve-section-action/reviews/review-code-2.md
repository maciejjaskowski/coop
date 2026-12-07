# Code review 2: resolve-section-action (commit cb07c59, rework of f460cbb)

Verdict: APPROVED

Checks run (sandbox off): backend `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`: 339 passed. UI file `tests/ui/test_0053_resolve_section_action.py`: 11 passed.

## Round 1 items

1. Reopen test (fixed). The test now monkeypatches `storage.now_iso` and asserts `resolved_ts == reopened_at`. Mutation in a temp copy (`git archive` into $TMPDIR; the reopen line `section.resolved_ts = now_iso()` removed): `test_agent_reply_in_resolved_section_reopens_it` FAILS (1 failed, 17 passed). The work tree was not touched.
2. Comments and rename (fixed). The three docstrings are removed (diff f460cbb..cb07c59). `reopen_resolved_section_on_agent_reply` is used in `storage.py` and `routes_comments.py`. `rg "reopen_resolved_section\b"` finds the old name only in the task file's Rework line (history). No comment added in the template diff.
3. 403 marker (fixed). `agents/coop-api.md` and ADR 0053 both say: the check is a marker, not authentication (ADR 0008), an agent that omits `agent_id` is not refused. `agents/architecture.md` line 53 now says "Implemented (accepted 2026-12-06)". Docs match the code. The reserved-id 400 before the doc lookup is documented.

## Other checks

- Failed-save revert: `setSectionResolved` reverts through `showSectionResolved(id, !resolved)` when `fetch` throws or `response.ok` is false. UI test `test_failed_save_reverts_the_optimistic_resolve_adr_0053` covers the network abort. I also checked HTTP 500 by hand (see review-ui-2): reverted too.
- Magic constants: new test constants are named (`MAX_TAB_PRESSES`, `FOCUS_OUTLINE_WIDTH`, `RESOLVED_SECTION_TERM`, touch sizes). The `#4f46e5` outline colour is a literal in CSS, like the file's other literal colours; accepted.
- ADR 0051 escaping kept: the id goes through `escapeHtml` and `CSS.escape` in the selector.

## Minor (not blocking)

- `test_button_and_chip_name_the_resolved_section_adr_0053` loops over a one-element tuple; the loop is pointless. Clean up when next touched.
- The failed-save revert is silent (no message to the user). The state is correct; a toast would be a follow-up.
- The ADR 0053 line in coop-api.md is now one very long line; harmless.

Verdict: APPROVED
