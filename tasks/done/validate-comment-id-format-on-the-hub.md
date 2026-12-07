---
ui_principle: No lost communication
adr: [adr/0044-pi-rpc-bridge-redispatch.md]
findings: []
severity: low
---

# Validate the format of a client comment id on the hub

## Problem
`routes_comments.py` (around line 528) accepts a comment id sent by the client without a check. The bridge now puts this id in the prefix of the pi prompt (`pass-comment-id-to-pi-so-its-own-reply-carries-it`). An id with newlines could add fake lines to that prefix. The risk is low, because the id comes from the owner's own client, but the hub should refuse a bad id.

## Acceptance criteria
- [ ] The hub accepts only a comment id that matches one fixed format (same as the ids the hub and the UI make), with a maximum length.
- [ ] A bad id gets a 4xx answer and no comment is stored.
- [ ] The API document `agents/coop-api.md` states the format.

## Test plan
- Backend test: post a comment with an id that has a newline, one that is too long, and one that is empty; assert the refusal and that no comment is stored. Post a valid id; assert it is kept.

## Implementation
- `POST /api/comment` refuses a client `id` that does not match `storage.COMMENT_ID_PATTERN` (`[A-Za-z0-9_-]{1,64}`, max length `COMMENT_ID_MAX_LENGTH`) with `400 {"error": "bad comment id"}`; nothing is appended to `comments.jsonl`. An absent id still gets a generated hex id.
- `agents/coop-api.md` states the format.
- Tests: `tests/test_0044_comment_id_format_validation.py` (newline, carriage return, empty, space, too long refused with nothing stored; hex UUID, dashed UUID, fallback id, max length kept; generated id matches the format). They failed before the fix (missing constant, then no refusal).
- Limits: only `/api/comment` is checked. `POST /api/tags` still takes a client `id` unchecked; the UI is unchanged (its ids already match).

## Review
Round 1: feature CHANGES REQUESTED, code APPROVED, UI not applicable (hub-only change). Main finding: a non-string `id` (number, bool, list, object) gave HTTP 500; also a missing trailing-newline test and a follow-up for `POST /api/tags`.
Round 2 (after rework): feature APPROVED, code APPROVED, as reported to the orchestrator. Rework: non-string `id` now gets the same 400, plus tests including a trailing newline.
Reports in `tasks/done/validate-comment-id-format-on-the-hub/reviews/`: only the round 1 reports were on disk; the round 2 reports were not found, so they are not archived.
Follow-ups: `add-null-id-test-for-post-comment` (no test for a null or missing id getting a hex id), `validate-tag-request-id-format-on-the-hub` (`POST /api/tags` client id unchecked; low priority).
