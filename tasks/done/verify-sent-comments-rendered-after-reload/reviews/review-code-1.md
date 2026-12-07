# Code review 1: verify-sent-comments-rendered-after-reload (d9d9bd4)

Verdict: APPROVE with minor notes (no blocking findings). One caveat: the new UI tests could not run here.

## Checks
- Full suite: `.venv/bin/python -m pytest -q -p no:tach` -> 308 passed, 1 skipped.
- The new file tests/ui/test_0017_sent_comment_survives_reload.py did NOT run: `playwright` is not installed in this worktree's .venv, so tests/ui/conftest.py skips the whole ui directory. Mutation check was therefore not possible. By reading, the tests are right:
  - test 1 fails if persistOutbox drops `sent` entries (no `[data-send-status=sent]` after reload).
  - test 2 fails if restoreOutbox turns `sent` back to `failed` (retryAllUnsent would repost, so comments.jsonl gets 2 lines).
  - test 3 fails if purgeConfirmedPending does not remove the restored entry (duplicate bubble or lingering SENT).
  Ask the owner or a playwright-enabled run to confirm, and to do the mutation run in a temp copy.
- Code comments: none added in the JS or the test (the test docstring is a module docstring, acceptable). The template version comment block is the existing changelog.
- Magic constants: test has `WAIT_MS = 15000` as a named constant (OK for tests). The JS repeats the literals "sent"/"failed" in 4 places (lines ~3903, 3907, 4058, 4064); this is the existing style, not new. Optional nit: a small status-name constant.
- Docs: ADR 0017 text, agents/ui-inventory.md and the template changelog agree (sent stays in Outbox until it lands; reload shows once as sent; not reposted). agents/coop-api.md: no API change, nothing to sync. agents/architecture.md: no flag change; its ADR 0017 line already says "amendment Proposed".
- ADR status: ADR 0017 header is `Status: Accepted` (unchanged by this commit, and was Accepted before). The amendment is tracked as Proposed in architecture.md. Agents did not accept anything. OK.
- Template header: version 62 and v62 changelog line consistent (renumber by merge agent ignored).
- Test name matches ADR number and name (0017 / sent comment).
- tasks/prioritized.csv row removed and task file moved: bookkeeping OK.

## Notes
1. Sensitive mode (ADR 0052, owner decision 2026-12-06) says the Outbox writes nothing to localStorage in sensitive mode. This commit adds more text to the persisted Outbox (the `sent` entries). That task is not implemented yet; when it lands, `persistOutbox` must also respect `SENSITIVE_MODE` and `sent` entries will then not survive reload in that mode. Worth a line in that task.
2. Optional concern: a `sent` comment the agent never lands stays in the Outbox forever (across reloads) and is shown as "sent, waiting to be read". This is correct while the agent is down, and the label is honest. A follow-up is warranted but low priority: an outbox expiry (config.yaml `outbox.sent_retention_*` with env override) or a "dismiss" on stale sent entries, and optionally pruning when the hub reports the comment id in comments.jsonl is unknown. Suggested name: `expire-stale-sent-comments-in-outbox`.
3. `postCommentText` duplicate check ignores `sent` entries, so re-sending the same text after reload creates a second bubble. Intended (user sends again), no change needed.
