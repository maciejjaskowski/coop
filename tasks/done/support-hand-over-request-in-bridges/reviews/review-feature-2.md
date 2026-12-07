# Feature review 2: support-hand-over-request-in-bridges (rework commit 15121ac)

Verdict: APPROVED

UI: not applicable (no markup change).

## Round-1 MUSTs
1. FIXED. `_produce_hand_over_note` raises when `reply.posted_own_reply`; no propose, `general` reply names the reason, the request is still answered. Test `test_0056_own_reply_during_hand_over_is_a_failure_with_no_proposal` checks no `pending_shared_note_proposal`, status `done`, reply text. Mutant (check removed), 2 runs: test fails both times.
2. FIXED. `_handle_hand_over` first calls `_is_open_hand_over`, which reads `HubClient.open_hand_over` (GET `/api/state`, key `hand_over`) and needs `id == hand_over_id` and `status == "pending"`. Verified against the hub: `routes_docs.py` adds `payload["hand_over"] = hand_over.view(doc)`; `hand_over.view` returns `{id, agent_id, requested_ts, status}` with status `pending|done|timed_out`, for the latest request only, absent after `stop_listening`. Field names match. Test `test_0056_answered_hand_over_is_not_handled_again_after_a_cursor_replay` (second daemon replays; only the new comment reaches pi). Mutant (check removed), 2 runs: test fails both times.

## SHOULDs
- `STATE_ROUTE` constant used in prompt and client: done.
- Own paragraph in `agents/coop-api.md`: done, text matches code.
- `_NoteBridge` subclasses `FakeBridge`: done.
- ADR 0056 `## Amendment (Proposed)`: added, status line says Proposed; the ADR header status stays Accepted (the amendment itself is Proposed). OK.

## Runs
Backend 501 pass; `scripts` 146 pass; `scripts/bridges` 110 pass; `.venv/bin/tach check` all modules validated (`tach` is not on PATH, only in the venv).

## Findings (non-blocking)
1. (low) Unanswered limits stay as documented: no owner agent instructions in the hand-over turn; a state read failure skips the request (owner sees time-out). Both are recorded in the task. Accept.
2. (low, info) Stale-check race: if the hub state read happens while the request is pending, but it times out during the pi turn, the late answer gets 404 and is logged. Documented limit.
