---
ui_principle: Testing
adr: []
findings: []
severity: low
---

# Test POST paths behind a path prefix and tidy the prefix test constants

## Problem
The prefix tests exercise only GET fetches and links. POST paths (new thread, new group, archive and unarchive, comment) are rewritten but no test clicks them behind a prefix. In `tests/ui/test_favicon.py`, `FAILED_API_REQUEST_FLOOR` duplicates `ERROR_STATUS_FLOOR`, and the tests wait only two animation frames before asserting no failed requests, so late fetches are missed. Found in the code and feature reviews of make-api-fetches-prefix-aware.

## Acceptance criteria
- [ ] A test creates a thread, archives it and posts a comment behind `/hubprefix` and sees no failed request.
- [ ] One floor constant remains for the HTTP error status.
- [ ] The tests wait for a known late signal (or network idle) instead of two animation frames.

## Test plan
- Mutation: make one POST path absolute; the new test fails.

## Implementation
- tests/ui/test_favicon.py: new test clicks add-group, new thread, archive, unarchive and posts a comment behind `/hubprefix`; asserts no failed response and that the POST paths are exactly `/hubprefix/api/{groups,docs,docs/archive,docs/archive,comment}`. `FAILED_API_REQUEST_FLOOR` removed (one `ERROR_STATUS_FLOOR`). Two-animation-frame wait replaced by `networkidle` in the load tests and by `expect_response` on `/api/comment` in the POST test.
- Mutation (twice): `/api/groups` POST made absolute in index.html: new test fails.
- Run: tests/ui/test_favicon.py 14 passed.
- Limit: `networkidle` is not usable after a comment (the page polls fast), so the POST test waits for the comment response. Unarchive is clicked on archive.html only; no comment-box edge cases.

## Review
Round 1: feature APPROVED, code CHANGES REQUESTED (minor, non-blocking). Outcome: APPROVED. Nits filed in follow-up tidy-path-prefix-test-nits: archive/unarchive clicks followed at once by `page.goto` (a 4xx/5xx could be missed; use `expect_response`), constants mid-file, repeated `/api/docs/archive` literal, inline `/api/section` and HTML body.
Reviews: tasks/done/path-prefix-test-hardening/reviews/ (review-feature-1.md, review-code-1.md).
