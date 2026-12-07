---
ui_principle: No lost communication
adr: [adr/0044-pi-rpc-bridge-redispatch.md]
findings: []
severity: low
---

# Test the item path and a reply failure in failed section creation

## Problem
`_report_failed_creation` in `scripts/bridges/daemon.py` has one test, for a failing section creation. A failing item creation (`new_item_title`) uses the same branch but has no test. No test covers a reply HTTP failure after the comment was landed in General. Found in the review of `report-failed-section-creation-in-pi-bridge`.

## Acceptance criteria
- [ ] A comment with a `new_item_title` that the hub refuses lands in General, gets a reply that names the failure, and the next comment is handled.
- [ ] When the reply POST fails after the land, the worker keeps running and handles the next comment.

## Test plan
- `scripts/bridges/test_daemon.py`: two new tests. Remove the call to `_report_failed_creation` locally; both fail.

## Implementation
- Added two tests in `scripts/bridges/test_daemon.py`: `test_failed_item_creation_lands_the_comment_in_general_and_reports_why` (item title `!!!` refused by the hub; comment lands in General, reply names title and reason, next comment handled) and `test_failed_reply_reporting_a_failed_creation_keeps_the_worker_running` (a `HubClient` subclass refuses the failure reply; comment still lands, worker handles the next comment). No production change.
- Tests run: `scripts/bridges/test_daemon.py` 29 passed. Backend suite (`--ignore=tests/ui`) 361 passed.
- Mutation evidence: replacing the `_report_failed_creation` call with `pass` fails the old section test and both new tests. Removing the `try/except` in `_report_failed_creation` fails the reply-failure test (worker loops on the same comment).
- Open questions: `tasks/review/` did not exist; I created it as the task asked.
- Limitations: the item test relies on the empty-slug refusal for `!!!`; other hub refusal reasons are not covered.

## Review
Round 1 (commit 0679dca): feature APPROVED, code APPROVED, UI N/A (test-only change, no UI). Reports in `tasks/done/test-item-path-and-reply-failure-in-failed-section-creation/reviews/`.
Evidence: `scripts/bridges/test_daemon.py` 29 passed on 5 runs; backend suite 361 passed (reviewers). Mutation 1 (failed-creation call replaced by `pass`): 3 tests fail. Mutation 2 (try/except removed in `_report_failed_creation`): the reply-failure test fails.
Known limitation (accepted): the item refusal reason is covered only for an empty slug; the reply-failure test covers only the section path (same branch).
Non-blocking nit: the test literals `"not created"`, `"!!!"`, `"empty slug"`, `"reply refused"` repeat across tests, and the two "not created" reply filters could share a helper.
