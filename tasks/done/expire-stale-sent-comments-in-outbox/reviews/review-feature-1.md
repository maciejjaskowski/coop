# Feature review, round 1: expire-stale-sent-comments-in-outbox (commit faab2cf)

Backend: `.venv/bin/python -m pytest -q -p no:tach` = 349 passed, 1 skipped.
UI file `tests/ui/test_0017_stale_sent_comment.py` = 6 passed.

## Acceptance criteria
1. Time limit, stale text, retry or discard, limit in ADR 0017: MET. `outbox.sent_stale_after_seconds: 900` in `config.yaml`; amendment bullet in ADR 0017 (amendment stays Proposed). Entry shows "sent, but not read by the agent yet" with "retry" and "discard", `data-send-status="stale"`.
2. Text kept, no second post without user action: MET. Retry and discard exist only as buttons. Mutation M6 (restore re-posts `sent` entries) is killed by the test.
3. Entry that lands before the limit is removed as before, no double show: MET by unchanged landing logic; the 0017 sent-reload tests pass. No new test, but no code change there.
4. Stale state survives reload (`sentAt` stored): MET.
5. `agents/ui-inventory.md` Send status section: MET.

## Mutation checks (git-archive temp copy of HEAD, `_template/doc.html` edited)
| Mutation | Result |
|---|---|
| M1 `isStaleSent` always false | killed |
| M2 restore ignores stored `sentAt` (uses now) | killed |
| M4 discard does not persist the outbox | killed (needs reload test; first full run was inconclusive because of a skip, rerun by `-k discard` failed as wanted) |
| M5 stale limit 0 (young entry shows stale) | killed |
| M6 restore turns `sent` into `failed` (auto re-post) | killed |
| M8 discard does nothing | killed |
| M7 retry posts under a NEW id | SURVIVED |

## Findings
1. (test gap, medium) "Retry is idempotent" is not tested. The seeded entry never landed, so retry posts for the first time; a retry under a new id still gives exactly one line (M7 survived). Add a test where the comment is already in `comments.jsonl` under the entry id (the agent read it late, or the earlier POST landed), click retry, and assert `comments.jsonl` still has one line and the entry goes away after landing.
2. (low) Criterion 3 has no new test for "lands before the limit, no double show". Existing 0017 tests may cover it; cite the test in the task file or add one for a `sent` entry that is already in `state.json`.

## Question for the owner (not a blocker)
The implementer chose 15 minutes (900 s). Is that the right limit? The agent may be slow on long runs; 15 min may mark honest waits as stale. It is one config value, with env override `INTERACTIVE_DOCS_OUTBOX_SENT_STALE_AFTER_SECONDS`.

Verdict: CHANGES REQUESTED
