# Code review, round 1: fix-flaky-hostile-pending-id-retry-test

Verdict: CHANGES REQUESTED

Checked against agents/REVIEW_CODE.md. The diff is test-only: `tests/ui/test_0051_server_generated_ids_in_handlers.py`.

- No comments added. OK.
- No magic constants: `COMMENT_PATH` and `HTTP_BAD_REQUEST` are named. OK.
- File name matches ADR 0051. OK.
- The test asserts behaviour: response status, request id, failed status, nothing stored, nothing executed. The mutation checks fail it (see the feature review).
- coop-api.md and architecture.md: no source change, so nothing to sync. OK.

## Findings
1. SHOULD: `assert not doc_file(slug, "comments.jsonl").exists() or doc_file(slug, "comments.jsonl").read_text() == ""` repeats the call and mixes two cases. Extract a named helper such as `stored_comment_lines(slug)` that returns `[]` when the file is absent, then assert `== []`.
2. SHOULD: `HTTP_BAD_REQUEST = 400` duplicates a constant. Use `http.HTTPStatus.BAD_REQUEST` instead of a new module constant.
3. NIT: The `expect_response` lambda matches by `endswith(COMMENT_PATH)`. Use `request.method == "POST"` as well so a future GET to the same path cannot match.
4. NIT: The test name is stale (see feature finding 4).
