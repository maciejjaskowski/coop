# Feature review 1: validate-comment-id-format-on-the-hub (751b48e)

Criteria
- Hub accepts one fixed format with max length: MET for strings. `[A-Za-z0-9_-]{1,64}`, `fullmatch` (trailing newline refused, verified: "abc\n" and 64 chars + "\n" give 400; unicode digits and "e-acute" give 400).
- Bad id gets 4xx, nothing stored: MET for strings. NOT MET for non-string ids (see 1).
- `agents/coop-api.md` states the format: MET.
- Absent id still gets generated hex id: MET. Explicit `null` id also gets a generated id (exclude_none): OK.
- Idempotent browser POST: unchanged (valid id path untouched). OK.

Client id sources checked
- `_template/doc.html:4390` `crypto.randomUUID()` (36 chars, hex+dash) or `"c"+Date.now()+hex`: both match. Outbox resend (line 4312) reuses the same id. No parent/reply id is sent as `id` (`parent_comment_id` is a separate extra field). Pi bridge/scripts do not POST `/api/comment` at all (they use land/reply/section/item). OK.

Tests run (sandbox off): backend 380 passed; `scripts` 111 passed; `scripts/bridges` 91 passed.
Mutation (git archive copy in $TMPDIR, pattern changed to `[\s\S]*`): 5 refusal tests fail on `assert 400 <= 200`, valid-id tests still pass. Tests do test the behaviour.

Findings
1. Non-string `id` gives HTTP 500. `PostCommentRequest` is `extra="allow"`, so `id` is unvalidated. Probed: number, true, false, list, object, float all raise `TypeError: expected string or bytes-like object` at routes_comments.py:127 (500, no 400). Before the change these did not crash the handler. This is a regression and breaks the "bad id gets 4xx" criterion. Fix: reject `not isinstance(id, str) or not fullmatch` with the same 400; add parametrized tests for number, bool, list, object.
2. `POST /api/tags` takes a client `id` unchecked. Acceptable as out of scope for this task: the pi bridge ignores tag_request lines (no `text`), so the prompt prefix cannot be reached. But the id is still written to comments.jsonl and used as the daemon cursor `since_id`, so a follow-up task for the same check is advised (low).
3. Test plan gap (minor): no test for a trailing newline id ("abc\n") that proves fullmatch semantics; add it to the refused list.

CHANGES REQUESTED
1. Return 400 for non-string `id` (fix the 500) and add tests.
2. Add a trailing-newline test case.
3. Create a follow-up task for `/api/tags` id validation.
