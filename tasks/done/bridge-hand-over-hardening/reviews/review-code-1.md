# Code review 1: bridge-hand-over-hardening (5 tasks)

Read agents/REVIEW_CODE.md in full (comments, magic constants, coop-api.md sync, architecture.md flags, test names per ADR).

Overall verdict: APPROVED (3 low, non-blocking findings).

## fetch-only-the-hand-over-field-in-open-hand-over: APPROVED
- No code comments added. Route constant is named (`HAND_OVER_ROUTE`), next to `STATE_ROUTE`.
- `agents/coop-api.md` documents the route (400/404/null, "bridge reads this narrow route"): in sync with the code.
- `agents/architecture.md`: no implementation flag touched; no setting added. `tach.toml`: no new module or import; `tach check` passes.
- No private cross-module imports (`hand_over.py` uses `storage.load_doc_state`, `view`).
- Test names: `tests/test_0056_...` with `test_adr_0056_...` and `test_0056_...` in test_daemon.py. Correct.
1. [fetch-only-the-hand-over-field-in-open-hand-over] (low) `scripts/bridges/hub_client.py` module docstring: the edited line is one long run (over 120 chars) after the deletion of the "no new hub-side route" sentence. Re-wrap the paragraph.
2. [fetch-only-the-hand-over-field-in-open-hand-over] (nit) `get_hand_over` catches `ValueError` from `load_doc_state` for a bad slug, while the sibling `POST /api/hand-over` and `answer` routes do not. The new behaviour is better; the siblings are inconsistent (a hostile slug there gives 500). Not for this batch; file a follow-up if wanted.

## fix-blank-line-before-post-thinking-in-bridge-daemon: APPROVED
- Whitespace only. Nothing else to check.

## share-logged-seconds-format-between-pi-rpc-and-its-test: APPROVED
- Naming follows `LOGGED_SECONDS_*`. `describe` now has one format path. No comments.
3. [share-logged-seconds-format-between-pi-rpc-and-its-test] (low) `LOGGED_SECONDS_PRECISION` and `ROUNDING_ERRORS_IN_A_LOGGED_DIFFERENCE` are exported from production `pi_rpc.py` but used only by the test; the second one is a test concern (how many rounded values a test subtracts). Keep `LOGGED_SECONDS_DECIMALS` (and arguably PRECISION) in pi_rpc.py; move the "2" to test_pi_rpc.py as a named constant. Mutation note: a margin of 0 flakes, so the margin must stay.

## test-hand-over-turn-without-owner-instructions-adds-no-block: APPROVED
- Test name carries ADR 0056, no comments, no constants. Uses existing helpers.

## test-changed-instructions-after-hand-over-reach-next-comment: APPROVED
- Test name carries ADR 0056, no comments, no magic values (`"Rule B."`, `"next"` are test data). Uses existing helpers.

## Docs sync
- coop-api.md: in sync. architecture.md: no change needed. tach.toml: no change needed; `tach check` passes.
- Note: `test_send_logs_durations_and_spawn_flag` name has no ADR number (pre-existing, task is under ADR 0047). Optional rename.
