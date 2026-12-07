# Feature review, round 1 - report-failed-section-creation-in-pi-bridge (366c3ba)

Checked against the task file, plan.md, adr/0044 amendment.

1. Comment lands in general: `_report_failed_creation` calls `hub.land(doc, "general", id)`. Test asserts the comment text is in the general section. OK.
2. One reply naming title and reason: test asserts exactly one reply with "not created", containing `!!!` and the hub reason "empty slug" (read from the hub JSON `error` field, matches routes_comments.py). OK.
3. Not fed to Pi: `_handle_line` returns True right after the report; the `bridge.send` is not reached. The test's later comment is the only `bridge.sent` entry. OK.
4. Worker stays alive: the next comment "still alive" is handled (test). OK.
5. Edge cases:
   - Item creation failure: same branch (title falls back to `new_item_title`), so it is covered by code. No test for it (non-blocking).
   - Hub unreachable: the `error` has no `.response`, so reason is `str(error)`; `land` then fails, it is caught and logged. The comment is not reported, which is acceptable because the hub cannot be reached. The worker survives.
   - Reply HTTP failure after a good land: caught and logged; the comment stays landed without a reply. No crash. Not tested (non-blocking).
   - Non-JSON or missing `error` field: falls back to `str(error)`.
6. Mutation check (git-archive temp copy, call to `_report_failed_creation` removed): the new test FAILS (1 failed, 25 passed). Test is meaningful.
7. Runs: full suite `pytest -q -p no:tach`: 349 passed, 1 skipped. scripts/bridges: 63 passed. No hub 8161/8123 or pi bridge touched. Worktree is clean, no files except this review added.

Non-blocking notes: add tests for the item path and reply failure; the commit also removes the task row from tasks/prioritized.csv, which plan.md assigns to the orchestrator at merge time.

Verdict: APPROVED
