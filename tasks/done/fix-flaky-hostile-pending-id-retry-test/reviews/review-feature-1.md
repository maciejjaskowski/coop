# Feature review, round 1: fix-flaky-hostile-pending-id-retry-test

Verdict: CHANGES REQUESTED

## Verified
- Root cause confirmed. Commit 35256e3 is an ancestor of HEAD. `post_comment` now returns 400 `bad comment id` for ids outside `[A-Za-z0-9_-]{1,64}`. `HOSTILE_PENDING_ID` has quotes, brackets and spaces, so retry-now can never reach `sent`. The old test waited for `SENT`, so it failed every time. It was not flaky.
- Product behaviour is right. The pi bridge puts the id in its prompt prefix (ADR 0044). Browser ids are UUIDs, so real users never hit the 400.
- The test still proves ADR 0051 intent:
  - Nothing executes: `assert_nothing_executed` runs before and after copy and retry.
  - Copy is unchanged: clipboard log equals `PENDING_TEXT`.
  - The id is sent unchanged: `post_data_json["id"] == HOSTILE_PENDING_ID`.
  - Nothing is written: `comments.jsonl` is absent or empty.
- Mutation on a `git archive` copy:
  - M1, validation dropped (`if False:`): the test fails at `assert 200 == 400`.
  - M2, raw `${entry.id}` in the inline retry handler: the test fails at `assert_nothing_executed`, with the injected element count at 1.
- Runs: the UI file passed 3 of 3 times (3 tests each). Backend: 445 passed.
- Path check: `tasks/review/` exists and holds the task file. plan.md says `tasks/review/<task>.md`, so the move is correct.

## Findings
1. MUST: The Evidence checkbox "The cause is stated in the task file" is not met. The task file in `tasks/review/` is unchanged, with no cause and no ticked boxes. Add the cause (35256e3 made the hub reject the hostile id with 400; the test expected `sent`), and say it was deterministic, not flaky.
2. SHOULD: The test does not check the response body. Assert the error is `bad comment id` so a 400 for another reason (bad doc slug, malformed body) cannot pass.
3. SHOULD: Evidence line 1 asks for 10 passes in a row; only 3 were run here. The implementer should state how many runs were done.
4. NIT: The test name still says "copies_and_retries". Retry now ends in a failed status. Consider "retry_is_refused_by_hub".
