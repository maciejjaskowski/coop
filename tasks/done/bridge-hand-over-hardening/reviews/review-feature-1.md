# Feature review 1: bridge-hand-over-hardening (5 tasks)

Branch task/bridge-hand-over-hardening, commits 1e590bc..322d2fe. UI review: N/A (no markup change).

Overall verdict: APPROVED (3 low, non-blocking findings).

## fetch-only-the-hand-over-field-in-open-hand-over (ADR 0056): APPROVED
- Does what the task asks. New `GET /api/hand-over?doc=` returns `{"hand_over": <view|null>}`; missing doc is 400, bad slug (`..%2Fx`) is 400, unknown doc is 404, no open request is `{"hand_over": null}`. The body equals the `hand_over` field of `/api/state` (test compares them).
- `HubClient.open_hand_over` now uses `HAND_OVER_ROUTE`; `test_0056_open_hand_over_reads_the_narrow_route_not_the_whole_state` asserts the only path requested is `/api/hand-over`.
- Auth: none, read-only, same as `/api/state` (ADR 0008). ADR 0057 (Proposed) covers only the three owner-only write endpoints; this route is not one of them. No conflict.
- Side effect: the route does not mark replies read (`/api/state` does, routes_docs.py ~l.173-183). Good: this was a hidden side effect of the old bridge call.
- Mutants killed (2 runs each): route returns null; missing doc 404 instead of 400; unknown-doc check removed; bad-slug ValueError catch removed (500); client back on `/api/state`.
1. [fetch-only-the-hand-over-field-in-open-hand-over] (low) No test proves the claimed "no mark-read side effect". The task Implementation lists it as a benefit, but nothing fails if the route later calls the state builder. Add one test: reply unread, call the route, comment still unread via `/api/state` `_unread_reply_ids`.
2. [fetch-only-the-hand-over-field-in-open-hand-over] (low) ADR 0056 does not mention the new read route; only `agents/coop-api.md` does. Acceptable for a small read route; consider one line in ADR 0056 or 0044 so the "bridge uses only pre-existing endpoints" statement stays true in the ADRs.

## fix-blank-line-before-post-thinking-in-bridge-daemon: APPROVED
- One blank line added in `daemon.py` between `_instructions_prefix` and `_post_thinking`. Whitespace only. Matches the task.

## share-logged-seconds-format-between-pi-rpc-and-its-test (ADR 0047): APPROVED with a flag
- Format and test tolerance both derive from `LOGGED_SECONDS_DECIMALS`. `describe` output is unchanged (`total`, `lock_wait` now go through `_format_seconds`; they are never None).
- Mutants: `mark_settled` = response time fails the test (2 of 2). Margin 0 flakes (1 pass, 1 fail), so the 2-precision margin is needed and works for rounding.
- Gap test: 10 of 10 passes alone, 15 of 15 under 10 CPU hogs.
3. [share-logged-seconds-format-between-pi-rpc-and-its-test] (low, unconfirmed) During my runs, `-q scripts` failed once on `test_send_logs_durations_and_spawn_flag` (one run of about 10; the machine was busy with other sessions). I could not reproduce it or capture the message. A rounding margin does not cover a late-read race (bridge thread read both `response` and `agent_settled` records after the 50 ms delay). If it appears again, the gap assertion needs a different basis. Another flake seen once in the same period: `test_0056_failed_hub_state_read_answers_the_hand_over_and_names_the_reason` (its stub overrides `open_hand_over`, so it does not use the new route; probably the existing wait-timing, not this batch).

## test-hand-over-turn-without-owner-instructions-adds-no-block (ADR 0056): APPROVED
- Test matches the AC (no `<agent_instructions>` in the sent message; hand-over id present). No product change.
- Mutants killed: signature check removed (`if False`), and "send only first time" variant.

## test-changed-instructions-after-hand-over-reach-next-comment (ADR 0056): APPROVED
- Test matches the AC: rule B is in the next message, which ends with the comment text. No product change.
- Mutants killed: signature check removed; "no prefix once anything was sent".

## Test runs (worktree, sandbox off)
- `pytest -q -p no:tach --ignore=tests/ui`: 547 passed.
- `pytest -q scripts`: 156 passed in 8 of 9 runs; 1 failed in the other runs (see finding 3 and the hand-over state-read flake).
- `pytest -q scripts/bridges`: 117 passed.
- `tach check`: All modules validated.
