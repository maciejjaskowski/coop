---
ui_principle: No lost communication
adr: [adr/0044-pi-rpc-bridge-redispatch.md]
findings: []
severity: medium
---

# Report a failed section creation to the user in the pi bridge

## Problem
When a comment has `new_section_title` (or `new_item_title`) and the hub refuses the creation (for example a title with no valid slug), the bridge logs the error and skips the comment. The comment is never landed and gets no reply, so the user sees nothing. This conflicts with the "No lost communication" principle. Found in the review of `bridge-handle-new-section-comments`; ADR 0044 text also does not yet describe section creation.

## Acceptance criteria
- [ ] When creation fails, the bridge lands the user's comment (in the General section) and posts a reply that says the section was not created and why.
- [ ] The worker of that doc keeps running and handles the next comment.
- [ ] `scripts/bridges/pi_skill_prompt.md` and `agents/coop-api.md` describe the behavior.
- [ ] ADR 0044 is amended or a new ADR (Proposed) records the behavior.

## Test plan
- `scripts/bridges/test_daemon.py`: a comment with title `!!!` lands in General, gets a reply that names the failure, and the next comment is handled.

## Implementation
- `scripts/bridges/daemon.py`: when section or item creation fails, `_report_failed_creation` lands the comment in `general` and replies there (tied to the comment) with the title and the hub's reason. The comment is not fed to Pi. The worker continues.
- Test: `scripts/bridges/test_daemon.py::test_failed_section_creation_lands_the_comment_in_general_and_reports_why`.
- Docs: `scripts/bridges/pi_skill_prompt.md`, `agents/coop-api.md`.
- ADR: amendment (Proposed) in `adr/0044-pi-rpc-bridge-redispatch.md`.

## Review
Round 1 (commit 366c3ba): feature APPROVED, code APPROVED, UI N/A (no UI change; only `scripts/bridges`, docs, ADR). No blocking findings. Reports in `tasks/done/report-failed-section-creation-in-pi-bridge/reviews/`.
Evidence: mutation check (call to `_report_failed_creation` removed) fails the new test; full suite 349 passed, 1 skipped; `scripts/bridges` 63 passed. ADR 0044 amendment stays `Proposed`.
Non-blocking notes:
- No test for a failing item creation (covered by the same branch in code) and none for a reply HTTP failure after a good land. Follow-up: `test-item-path-and-reply-failure-in-failed-section-creation`.
- "General" in the reply text and the `general` id are two literals of one concept; acceptable.
