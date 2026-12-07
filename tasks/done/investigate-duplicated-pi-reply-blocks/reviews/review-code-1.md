# Code review 1: investigate-duplicated-pi-reply-blocks (commit 8f3eb7f)

Scope: backend only (`scripts/bridges/base.py`, `pi_rpc.py`, `daemon.py`, tests, ADR 0044). UI review N/A.

## Checklist (agents/REVIEW_CODE.md)
- No comments in code: pass. The diff adds no `#` comments, in source or tests. It adds docstring and module-doc text only, in the style already used.
- No magic constants: pass. `REPLY_ENDPOINT_PATH` and `SHELL_TOOL_NAME` are named constants. Minor: the literal `"answered"` in `daemon.py` has no constant, like the existing `"working"` literal. Consistent with existing code; a shared constant for both is a good cleanup. Not blocking.
- Docs in sync: pass. `agents/coop-api.md` documents `POST /api/reply`; its contract is unchanged (empty text plus `comment_state` was already used for "working"). `scripts/bridges/pi_skill_prompt.md` is unchanged and still true. Module docs in `daemon.py` and `pi_rpc.py` and the `BridgeReply` docstring were updated. No implementation flag in `agents/architecture.md` is touched.
- No private cross-file imports: pass. No new imports across files.
- ADR 0044 amendment is Proposed only: pass. The ADR header status is not changed.
- Test file names versus ADR: tests are in the existing `test_pi_rpc.py` and `test_daemon.py`. No issue.

## Code notes (minor, not blocking)
- `test_daemon.py` uses a module-level `global _HUB_FOR_FAKE_PI` set by the `client` fixture. It works but is fragile; passing the client into `FakeBridge` would be cleaner.
- `_is_reply_call` matches a substring of the whole command. This is the documented limitation.
- A `tool_execution_end` with no earlier start is ignored safely.

## Tests
- `.venv/bin/python -m pytest -q -p no:tach`: 326 passed, 1 skipped.
- `scripts/bridges`: 60 passed.
- Mutation check on a `git archive` copy in a temp dir:
  - Remove the `posted_own_reply` branch in `daemon.py`: `test_a_turn_where_pi_replied_itself_gives_one_answer_and_no_duplicate_blocks` FAILS (as it should).
  - Force `posted_own_reply=False` in `pi_rpc.py`: `test_reply_posted_by_pi_itself_is_reported[successful-reply-call]` FAILS.
- Hubs 8161/8123 and the live pi bridge were not touched. The bridge log was read only.

Verdict: APPROVED
