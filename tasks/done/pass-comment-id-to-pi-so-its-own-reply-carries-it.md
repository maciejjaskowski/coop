---
ui_principle: No lost communication
adr: [adr/0044-pi-rpc-bridge-redispatch.md, adr/0047-reply-kind-thinking-vs-final.md]
findings: []
severity: low
---

# Pass the comment id to pi so its own reply carries it

## Problem
When pi posts its answer itself, the bridge posts no thinking reply (ADR 0047), because the bridge cannot link pi's reply to the comment. The thinking of that turn is lost. Found in the review of `investigate-duplicated-pi-reply-blocks`.

## Acceptance criteria
- [ ] The bridge gives pi the comment id and `scripts/bridges/pi_skill_prompt.md` tells pi to send it in `POST /api/reply`.
- [ ] The bridge attaches the thinking to pi's own reply, as ADR 0047 describes, when pi posts itself.
- [ ] A turn where pi posts itself still gives one answer block (no duplicate).

## Test plan
- `scripts/bridges/test_daemon.py`: a turn with a pi own post and thinking gives one answer with its thinking and `answered` state.

## Implementation
- `Bridge.send` takes `comment_id`; the daemon passes the landed comment's id. The pi-rpc prompt prefix gets a `<comment_id>` line. `pi_skill_prompt.md` tells pi to send it as `comment_id` in `POST /api/reply`, so pi's own reply links to the comment (hub sets `answered`).
- When pi posts itself, the daemon now posts `BridgeReply.thinking` as a `kind="thinking"` reply (ADR 0047), then the `answered` marker. It still posts no final text, so one answer block.
- Tests: `scripts/bridges/test_daemon.py` (comment id reaches the bridge; own post with thinking gives answer + thinking + `answered`; own post without thinking gives one block), `test_pi_rpc.py` (prefix contains `<comment_id>`). Full backend run `pytest -q -p no:tach --ignore=tests/ui`: 361 passed.
- Mutation evidence (git archive copy, deleted after): removing the thinking post fails the own-post-with-thinking test; removing the `<comment_id>` prefix fails `test_send_roundtrip` and `test_section_id_is_prefixed_into_the_outgoing_message`.
- Open questions: none.
- Limitations: pi posts during the turn, so the thinking reply lands after pi's answer in `replies`, not strictly before it as ADR 0047 describes for bridge posts. The hub has no reply-ordering or insert-before field; the UI renders each by `kind`. If pi omits `comment_id`, the bridge's `answered` marker still sets the state.

### Rework 1
- Fixed `test_send_logs_lock_wait_when_another_send_holds_the_lock`: the thread call now passes `comment_id`. No other `send(` call lacked it.
- Added `test_default_skill_prompt_tells_pi_to_send_comment_id` (criterion 1, prompt half).
- Wrapped long lines (`pi_rpc.py` module docstring, `_send_locked` signature, two test asserts).
- Tests: `pytest -q scripts/bridges`: 70 passed. `pytest -q -p no:tach --ignore=tests/ui`: 361 passed.
- Honest limitation (owner question): the thinking reply lands after pi's own reply, but ADR 0047 says before. The hub has no ordering field. Owner must decide: accept, or change ADR 0047 or the hub.

## Review
Round 1 (commit 0741ee2): feature CHANGES REQUESTED, code CHANGES REQUESTED. Blocking: `test_send_logs_lock_wait_when_another_send_holds_the_lock` in `scripts/bridges/test_pi_rpc.py` called `bridge.send` without `comment_id`, so the thread died with TypeError and the test failed (`pytest.ini` has `testpaths = tests`, so `scripts/bridges` must be run explicitly). The skill-prompt text also had no test.
Round 2 (commit 63d320e, merge ea5833b in between): feature APPROVED, code APPROVED, UI N/A. Fixes: the lock-wait test passes `comment_id`; `test_default_skill_prompt_tells_pi_to_send_comment_id` is real (fails when `comment_id` is removed from `pi_skill_prompt.md`). Reports in `tasks/done/pass-comment-id-to-pi-so-its-own-reply-carries-it/reviews/`.
Evidence: `scripts/bridges` 70 passed; full suite 361 passed.
Open owner question: when pi replies itself, the thinking reply lands AFTER pi's own reply, but ADR 0047 says thinking comes strictly before. The UI renders by `entry.kind === "thinking"`, not by position, so the user sees one answer block with its thinking either way. Is the order a problem?
Follow-up filed: `validate-comment-id-format-on-the-hub` (hub accepts a client comment id unvalidated).
