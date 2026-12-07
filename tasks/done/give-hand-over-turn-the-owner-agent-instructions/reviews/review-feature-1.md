# Feature review 1: give-hand-over-turn-the-owner-agent-instructions

Verdict: APPROVED

UI review: N/A. `git diff HEAD~1` touches only scripts/bridges/daemon.py, scripts/bridges/test_daemon.py and task files; no markup.

## Checked against the code
- Hand-over turn carries the block: `_produce_hand_over_note` sends `prefix + prompt` with the prefix from `_instructions_prefix`, as a comment turn does. Block comes before the prompt (test asserts order).
- No owner instructions: `active is None` and signature None equals `instructions_signature_sent` None, so the prefix is "" and no empty block is added. (Not covered by a dedicated hand-over test; existing `test_0056_hand_over_request_is_answered_with_a_proposed_shared_note` runs without instructions and passes.)
- After success the signature is recorded, so the next comment sends only `next` (test).
- Changed instruction after the hand-over: the signature differs, so the next comment sends it again (same `_instructions_prefix` path as `test_0056_changed_instructions_are_given_again_with_the_next_comment`).
- Crash: `instructions_signature_sent = None` and paused; the restart path also clears it.
- Earlier failure paths unchanged: `posted_own_reply` raises after the send (failure reply, no proposal; test 1160); stale or replayed requests are dropped by `_is_open_hand_over` before any send (test 1170); paused, empty note, refused proposal tests pass.

## Limitation assessment
A failed non-crash hand-over turn (own reply, empty note) still marks the block as sent. Same as comment turns: they record after any non-crash send too. The model received the block, so the state is accurate. Acceptable.

## Findings
1. (low, optional) No test that a hand-over on a doc without instructions adds no block. Behaviour is correct; the existing happy-path test only checks the id appears. Not blocking.
2. (low, optional) No test that a changed instruction after a hand-over reaches the next comment. Covered by shared code path. Not blocking.

## Runs
pytest --ignore=tests/ui: 501 passed; scripts: 151 passed; scripts/bridges: 112 passed; tach check OK. (Inside the sandbox 7+1 tests fail with PermissionError on socket bind; they pass unsandboxed.)
