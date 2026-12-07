# Feature review 1: test-item-path-and-reply-failure-in-failed-section-creation

Verdict: APPROVED (UI N/A, test-only)

## Criteria
1. Item creation refused by hub lands in General, reply names the failure, next comment handled: MET.
   `test_failed_item_creation_lands_the_comment_in_general_and_reports_why` posts `new_item_title="!!!"`, waits for the next comment to reach the bridge, asserts the comment is in General, exactly one "not created" reply, and that it contains the title and "empty slug". Mutation (call replaced by `pass`) fails it.
2. Reply POST failure after landing keeps worker running: MET.
   `test_failed_reply_reporting_a_failed_creation_keeps_the_worker_running` uses a HubClient subclass that raises on the failure reply; asserts comment landed, no failure reply, and next comment handled. Removing try/except in `_report_failed_creation` makes it fail (worker loops on the same comment).

## Evidence
- test_daemon.py run 5 times: 29 passed each time.
- Backend suite `--ignore=tests/ui`: 361 passed.
- Mutation 1 (call -> pass) on a git-archive copy: 3 failed (old section test, both new). Mutation 2 (no try/except): reply-failure test fails (loops on the same comment).
- Diff: only test_daemon.py and the task file move (todo -> review). No forbidden files. No production change.

## Notes
- tasks/review/ missing: not a problem. Git tracks files, not directories; earlier tasks (366c3ba) added files under tasks/review/ the same way and a33ed89 removed them on done.
- Limitation (accepted): item refusal reason covered only for empty slug; reply-failure test covers only the section path (same branch).
