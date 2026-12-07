# Feature review, round 2: expire-stale-sent-comments-in-outbox (rework ffefbc5)

Backend: `.venv/bin/python -m pytest -q -p no:tach` = 349 passed, 1 skipped.
UI file `tests/ui/test_0017_stale_sent_comment.py` = 11 passed (one run, no flake).

## Round-1 findings
1. Retry idempotence test (was medium): FIXED. `test_retry_of_comment_already_stored_under_entry_id_adds_no_line` posts the comment under the entry id, clicks retry, lets it land in `state.json`, then asserts one line in `comments.jsonl` and one bubble.
   Mutation re-run (git-archive temp copy of HEAD, `retryStaleSent` changed to post under `id + "-new"`): the new test FAILS (`assert len(comment_lines(slug)) == 1`). `test_retry_posts_once_and_returns_to_sent` still passes under the mutation, as in round 1, so the new test is the one that kills M7.
2. Lands before the limit (was low): FIXED. `test_entry_that_lands_before_the_limit_is_shown_once` seeds a young `sent` entry, lands it in `state.json`, asserts the entry goes away, one bubble, no stale element.

## Acceptance criteria
All five stay MET. New config key `outbox.sent_stale_after_ms` (900000) is consistent in config.yaml, model, ADR 0017 amendment (still Proposed), ui-inventory and the task file.

## Question for the owner (not a blocker)
Is 15 minutes (900000 ms) the right limit? Env override `INTERACTIVE_DOCS_OUTBOX_SENT_STALE_AFTER_MS`.

Verdict: APPROVED
