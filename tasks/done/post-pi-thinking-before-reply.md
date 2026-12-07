---
ui_principle: No lost communication
adr: [adr/0047-reply-kind-thinking-vs-final.md]
findings: []
severity: medium
---

# Post the pi thinking reply before pi's own reply

## Problem
ADR 0047 says the bridge posts the `kind="thinking"` reply strictly before the final-answer reply. When Pi posts its own reply with `curl` during the turn, the bridge posted the thinking after `agent_settled`, so the thinking showed after Pi's answer.

## Acceptance criteria
- [ ] In a turn where Pi posts its own reply, the thinking reply is posted before Pi's reply.
- [ ] A turn posts at most one thinking reply; thinking produced after Pi's own reply is not posted.
- [ ] A turn without a Pi reply call keeps today's order and behavior.
- [ ] ADR 0047 has a Proposed amendment.

## Test plan
- `scripts/bridges/test_pi_rpc.py`: the three `test_adr_0047_*` tests on `post_thinking`.
- `scripts/bridges/test_daemon.py`: the order of replies in a turn where Pi replied itself is thinking, then Pi's reply.

## Implementation
- Root cause: `pi_rpc.py` returned the thinking only at `agent_settled`; `daemon.py` posted it then, after Pi's own `curl` reply.
- `scripts/bridges/pi_rpc.py`: `send()` takes an optional `post_thinking` callback. On a `toolcall_end` event that completes a reply call, the thinking so far goes to the callback, before Pi runs the call. Later thinking is dropped.
- `scripts/bridges/base.py`: `ThinkingPoster` type and the new `send()` parameter.
- `scripts/bridges/daemon.py`: passes a callback that posts `kind="thinking"`.
- Tests: see the test plan. The old daemon test sorted the replies and hid the bug; it now checks the order.
- Rework: a failing `post_thinking` call is logged and the turn continues (`test_adr_0047_a_failing_thinking_post_does_not_cut_the_turn_short`); the fallback order is tested at daemon level and stated in the ADR amendment; constants and helpers (`_completes_reply_call`, `_hand_over_thinking`) replace the long `elif`; the daemon uses `_post_thinking` instead of a lambda; `agents/architecture.md`, `agents/coop-api.md` and `CONTEXT.md` are updated.
- ADR: amendment (Proposed) in `adr/0047-reply-kind-thinking-vs-final.md`.

## Review
- Rounds: 2. Round 1: feature CHANGES REQUESTED (hub error mid-turn, no end-to-end order test, fallback not in ADR), code CHANGES REQUESTED (docs, constants, long lines), UI N/A (no markup change). Round 2 (d4c9bd3): feature APPROVED; code verdict CHANGES REQUESTED with two low items only (accepted by the owner as non-blocking).
- Merge (no template change): backend 445 passed, scripts 116 passed, scripts/bridges 96 passed. One earlier `scripts` run had `test_pi_rpc.py::test_send_logs_durations_and_spawn_flag` fail once; three reruns passed (flaky timing).
- Non-blocking findings left open (follow-up filed): daemon module docstring line 91 is 108 chars; long test name in `test_daemon.py` line 220; a few pre-existing long lines; broad `except Exception` in `_hand_over_thinking` is intended.
- ADR 0047 amendment stays Proposed; the human must accept it.
- Reports: `tasks/done/post-pi-thinking-before-reply/reviews/`.
