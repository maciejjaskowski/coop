---
ui_principle: No lost communication
adr: [adr/0044-pi-rpc-bridge-redispatch.md]
findings: []
severity: low
---

# Add a test for a null or missing id on POST /api/comment

## Problem
`POST /api/comment` gives a hex id to a comment that has no `id`, or an explicit `null` id. The check added by `validate-comment-id-format-on-the-hub` keeps this path working, but no test proves it. A later change to the check could break it without a failing test.

## Evidence
- Feature review round 1 of `validate-comment-id-format-on-the-hub`: explicit `null` id gets a generated id (probed by hand, not covered by a test).

## Acceptance criteria
- [x] A test posts a comment with no `id` and asserts a hex id is stored and returned.
- [x] A test posts a comment with `"id": null` and asserts the same.

## Test plan
- Backend test in `tests/test_0044_comment_id_format_validation.py`.

## Implementation
- Added `test_comment_without_id_gets_a_hex_id_that_is_stored_and_returned` and `test_comment_with_null_id_gets_a_hex_id_that_is_stored_and_returned` to `tests/test_0044_comment_id_format_validation.py`. Both assert a 32-char lowercase hex id is returned and present in `comments.jsonl`.
- Mutation check: removing `exclude_none=True` in `post_comment` fails the null-id test; replacing the generated id with a fixed string fails both tests.
- No production code or API doc change (behavior already documented).

## Review
Round 1: feature APPROVED, code CHANGES REQUESTED (4 findings: magic hex pattern, fragile string assertion, duplicated helper, helper placement), UI N/A (test only). Round 2: code APPROVED (narrow re-check by the orchestrator on d218fb0; all findings fixed). Reports in `tasks/done/add-null-id-test-for-post-comment/reviews/`.
Merge: `upgrade` merged into the branch with no conflicts. No template change, so no version renumber.
Non-blocking follow-ups from the feature review:
- The no-id test overlaps the older `test_absent_comment_id_is_generated_in_the_valid_format`; consider deleting the older test in a later cleanup.
- `agents/coop-api.md` lists `id?` as optional but does not say that an absent or null `id` gets a generated hex id. Optional one-line doc addition.
