# Code review 1 - fix-flaky-slow-docs-pi-reply-test (0e0b820)

Verdict: CHANGES REQUESTED

Checked against agents/REVIEW_CODE.md. Tests: 359 passed, 1 skipped.

## Findings
1. Name mismatch. `SLOW_SEND_RELEASE_TIMEOUT_SECONDS` says "slow", but the test, class and events say "blocked". Rename to `BLOCKED_SEND_TIMEOUT_SECONDS` (or similar).
2. One constant (10.0) is used for three different waits: the send start, the fast reply, and the release of the blocked send. Give each a clear name, or one name that says "upper bound for any wait in this test". Also the constant name says "release" but it is used as a wait bound too.
3. Hard-coded value: 10.0 is a module literal in the test file, not in config.yaml with env override. For a test-only bound this is acceptable if you say so in the task. Please confirm, or move it. `_wait_until` still has its own default `timeout=2.0, interval=0.01` (old code, not touched).
4. No new comments in the diff. Old comments removed. Good. The module docstring still describes the old model? It is unchanged and not wrong. OK.
5. No private cross-module use. `_post_comment`, `_section`, `_wait_until` are same-module helpers. The old `bridge._delay` private access is gone. Good.
6. Test name has ADR number (`test_adr_0044_...`). Good. The file name `test_daemon.py` has no ADR number (old, not part of this task).
7. The mutation weakness in review-feature-1.md finding 1 also needs a code change (post fast comment after `blocked_send_started`).
