---
ui_principle: No lost communication
adr: [adr/0044-pi-rpc-bridge-redispatch.md]
findings: []
severity: low
---

# Validate the format of a client id on POST /api/tags

## Problem
`POST /api/tags` takes a client `id` without a check. The pi bridge ignores tag_request lines, so the pi prompt prefix cannot be reached. But the id is written to `comments.jsonl` and used as the daemon cursor `since_id`. The hub should refuse a bad id, as `POST /api/comment` now does.

## Evidence
- Feature review round 1 of `validate-comment-id-format-on-the-hub`, item 2.

## Acceptance criteria
- [x] `POST /api/tags` accepts only an id that matches `storage.COMMENT_ID_PATTERN`; a non-string id is refused too.
- [x] A bad id gets 400 and nothing is stored.
- [x] `agents/coop-api.md` states the format for this route.

## Test plan
- Backend test: newline, too long, empty, and non-string ids are refused with nothing stored; a valid id is kept.

## Implementation
- `POST /api/tags` refuses a client `id` that fails `storage.is_valid_comment_id` (`[A-Za-z0-9_-]{1,64}`, string only) with `400 {"error": "bad comment id"}`; nothing is appended to `comments.jsonl`. A null or absent id still gets a generated hex id.
- `SetTagsRequest.id` is now `Any` so a non-string id reaches the route check and gets the same 400 (not a pydantic 422). An empty string is now refused; before it was silently replaced by a generated id.
- `agents/coop-api.md` states the format in the Tags section. `agents/architecture.md` needs no change (no comment id text there).
- Tests: `tests/test_0044_tag_request_id_format_validation.py` (newline, carriage return, empty, space, too long, trailing newline, int, float, bool, list, object refused with nothing stored; hex, dashed, fallback, max-length kept; null and omitted id generate a valid id). 12 failed before the fix.
- Limits: the UI is unchanged. The error text is "bad comment id", shared with `/api/comment`.

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (backend only; the reviewer approved). No round 2. Reports in `tasks/done/validate-tag-request-id-format-on-the-hub/reviews/`.
Merge: `upgrade` merged into the branch with no conflicts. No template change, so no version renumber.
Non-blocking notes:
- An empty string id is now refused (400); before it got a generated id. No in-repo client sends one. Documented in `agents/coop-api.md`.
- The browser ignores the response of `/api/tags`; a 400 would leave the optimistic tag pending. Only a hand-made client can hit this.
- Mutation check by the feature reviewer: 10 failed / 8 passed on a partial mutation (the task says 12 failed before the fix). The tests bite.
