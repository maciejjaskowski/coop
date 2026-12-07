# Feature review 2: edit-agent-instructions-in-the-ui

Commit e853970 on 137bbb5. Verdict: **APPROVED**.

## Evidence run
- Backend `-p no:tach --ignore=tests/ui`: 462 passed, 7 failed. All 7 are `tests/test_token_usage.py` (socket bind, review sandbox, as in round 1). `scripts`: 117 passed. `scripts/bridges`: 97 passed.
- UI `tests/ui/test_0056_agent_instructions_editor.py`: 23 passed.
- Mutation checks on a `git archive` copy: remove the text-length check -> 2 tests fail; remove the variant-count check -> 1 fails; remove the hook-length check -> 1 fails.

## ADR 0056 (now Accepted, 2026-12-06)
- Q1 per Doc for now: still met (`<doc>/agent_instructions.json`, no group store).
- Q2 any hooks: still met (`before_reply`, `on_comment`, `on_stop`; stored and delivered, hub runs none).
- Q3 hand-over timeout 5 min: third task, out of scope here.
- Q4 "A, check B if willing": A (Version diff of text and hooks) is done. B is not built. Correct.
- All six acceptance criteria from round 1 still hold: the tests above and the UI file pass.

## Round 2 requirements
- GET returns `limits` (`max_variants`, `max_name_length`, `max_text_length`, `max_hook_text_length`): met, `test_0056_limits_are_returned_from_config`.
- PUT enforces the caps with 400 `{"error"}` and writes no control line: met (a test per cap, at-limit accepted, over-limit refused, `test_0056_refused_save_writes_no_control_line`). Env override tested.
- Browser-only is not enforced until ADR 0057 is accepted: documented in `agents/coop-api.md`.
- Bridge slash command (round 1 Should 1): met. `/clear` goes verbatim, the block goes with the next normal comment, the signature is stored after `send` returns and reset on crash and restart. Both cases have `test_0056_` tests.
- coop-api.md errors (round 1 Should 3): met (404, two doc 400, variants 400, limit 400).

## Must
None.

## Should
1. Round 1 Should 2 is half done: the follow-up todo task "apply owner-request marker to PUT /api/agent-instructions" (blocked on ADR 0057) does not exist in `tasks/todo/` or `tasks/prioritized.csv`. The implementer left it to the orchestrator. Orchestrator: create it before merge.

## Nit
1. The pi prompt now says the block waits for the next normal comment; round 1 Nit 3 is covered.
2. Earlier nits (second-tab refresh, per-hook on/off flag) stay open and are fine.
