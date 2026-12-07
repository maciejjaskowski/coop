# Feature review 1 - pass-comment-id-to-pi-so-its-own-reply-carries-it

Verdict: CHANGES REQUESTED

UI: N/A (bridge only).

## Criteria
1. Bridge gives pi the comment id; skill prompt tells pi to send it: PARTLY TESTED. Bridge side: `test_the_bridge_is_given_the_comment_id...` (daemon) and the `<comment_id>` prefix asserts in `test_pi_rpc.py` (mutation: removing the prefix line fails 4 tests). Skill-prompt side (`pi_skill_prompt.md` text) has NO test; only reviewed by reading (text is correct).
2. Thinking attached to pi's own reply: tested by `test_a_turn_where_pi_replied_itself_gives_one_answer_with_its_thinking_and_answered_state` (mutation: removing the thinking post fails it). Order deviates from ADR 0047 (see below).
3. One answer block, no duplicate: tested by the same test and by the no-thinking test.

## Findings
1. BLOCKING: `scripts/bridges/test_pi_rpc.py:496` (`test_send_logs_lock_wait_when_another_send_holds_the_lock`) still starts `threading.Thread(target=bridge.send, args=("doc-w1","hello","sec-1"))` without `comment_id`. The thread dies with `TypeError: send() missing ... 'comment_id'`, never holds the lock, so `lock_wait` is 0 and the test fails. Reproduced deterministically (fails 5 of 5 on this branch, passes 5 of 5 on `upgrade`). The implementer's "361 passed" does not catch it, because `pytest.ini` has `testpaths = tests`; `scripts/bridges` must be run explicitly. Fix: add `"comment-1"` to the args.
2. Ordering (limitation 2): the thinking reply lands AFTER pi's answer in `replies`; ADR 0047 says "strictly before". The criterion says "as ADR 0047 describes", but the point of the criterion (thinking not lost, linked to the turn, one answer block) is met. The UI (`_template/doc.html:1008`) renders by `entry.kind === "thinking"`, not by position, so display is correct (collapsed thinking block). I do not count this as a criterion violation; it is an ADR-wording matter. OWNER QUESTION: accept "thinking may follow pi's own reply when pi posts during the turn" and add that sentence to ADR 0047/0044 (not edited by reviewer), or require ordering (would need a hub ordering field).
3. Non-blocking: `agents/coop-api.md` documents `kind`? (grep finds no `thinking`/`kind` in it) - pre-existing gap; the doc does not say pi should send `comment_id` for its own reply either, though the `comment_id` semantics there are already correct.

## Runs
- `pytest -q -p no:tach --ignore=tests/ui` x3 outside sandbox: 361 passed each (inside sandbox 7 token_usage tests fail from the sandbox, unrelated).
- `pytest scripts/bridges` x3: 1-2 failed each (the lock_wait test; one run also had a second flaky failure). On `upgrade`: 67 passed.
- Mutation (git archive copy, deleted): thinking post removed -> own-post-with-thinking test fails; `<comment_id>` prefix removed -> 4 tests fail.

## Security
`comment_id` is unvalidated on the hub: `POST /api/comment` accepts a client `id` (`body.id or uuid4`, `routes_comments.py:528`, model `id: str | None`). A crafted id with newlines could add fake tag lines in the prompt prefix. Risk is low: the same author already controls the comment text, which goes verbatim into the same prompt. An odd id only makes pi's reply 404 on unknown `comment_id`; the bridge's own `answered` marker still uses the real id. Non-blocking; optional hardening: validate id format hub-side.
