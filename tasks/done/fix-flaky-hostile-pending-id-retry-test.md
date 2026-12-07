---
ui_principle: No lost communication
adr: [adr/0051-sanitize-rendered-markdown.md]
findings: []
severity: medium
---

# Fix test_hostile_pending_id_is_rejected_by_hub_and_never_runs_script

## Problem
tests/ui/test_0051_server_generated_ids_in_handlers.py::test_hostile_pending_id_is_rejected_by_hub_and_never_runs_script fails on the parent branch. The retry-now step is flaky or broken.

## Evidence
- [x] The test passes 10 runs in a row (10 consecutive runs by the implementer, 3 by the reviewer). The retry-now defect does not exist; the test was stale.
- [x] The cause is stated in the task file.

## Acceptance criteria
- Reported by the orchestrator on the parent (upgrade) branch.

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation
- Root cause: deterministic, not flaky. Commit 35256e3 (`validate-comment-id-format-on-the-hub`) made `POST /api/comment` answer 400 `bad comment id` for ids outside `[A-Za-z0-9_-]{1,64}`. The test seeds a hostile pending id (quotes, brackets, `<img`), so retry now always got 400 and the wait for `[data-send-status=sent]` always timed out. The test was stale; the hub is right, because the browser makes UUID ids and only a tampered outbox holds such an id. No template change, no version bump.
- Change: the test is renamed `test_hostile_pending_id_is_rejected_by_hub_and_never_runs_script`. After the retry-now click it asserts the POST carries the hostile id unchanged, the hub answers 400 `bad comment id`, the entry shows `failed`, `comments.jsonl` holds no line, and no script ran.
- Tests: the UI file passed 10 consecutive runs before the rework and 3 after it. The old test failed on every run before the change.
- Limitations: the retry-now success path with a valid id stays covered by tests/ui/test_0017_offline_outbox.py. A tampered-id entry stays `failed` and retries with backoff until the user discards it.

## Review
- Rounds: 2. Round 1 (feature and code) asked for changes; round 2 (rework commit 11caa13) was approved.
- Round 1 findings: the task file lacked the cause (MUST); no check of the response body; run count not stated; helper for stored comment lines; use `http.HTTPStatus.BAD_REQUEST`; match POST method in `expect_response`; stale test name. All fixed in the rework.
- Outcome: approved at 11caa13. No template change, no version bump. Reports in `tasks/done/fix-flaky-hostile-pending-id-retry-test/reviews/`.
