# Feature review 2: pi-bridge-prompt-names-doc-slug (HEAD b23ee0a)

Verdict: APPROVED

Tests: `.venv/bin/python -m pytest -q -p no:tach scripts/bridges tests` (outside sandbox): 348 passed, 1 skipped, 0 failed.

## Acceptance criteria
1. Message holds `<doc>`: met. `PROMPT_MESSAGE_TEMPLATE` is used in `_send_locked`; three roundtrip tests (test_pi_rpc.py lines 148, 161, 224) assert the exact echoed `<doc>..</doc>\n<section_id>..</section_id>\ntext`. `pi_skill_prompt.md` matches.
2. Reply join: met. Rule: a text delta that does not directly follow a text delta starts a new block; `REPLY_BLOCK_SEPARATOR` is added unless a newline sits at the join. `previous_event_was_text_delta` is updated at the loop end for every non-returning event. One parametrized test covers 6 cases, including the real `text_end`/`text_start` sequence, thinking between blocks, and both newline cases. Exact-equality asserts.
3. Slow reply: met by a follow-up. `tasks/todo/log-pi-bridge-send-timing.md` exists, has criteria and a test plan, and is added to `tasks/prioritized.csv`. The task notes state the cause is unknown (no data in the logs).

## Round-1 findings
1. Real event sequence test: fixed (`real-text-end-then-text-start`).
2. Weak and redundant tests: removed.
3. `text_end.content` ignored: documented as a known limitation in the task and in the ADR.
4. Newline at join: fixed (`_newline_at_join`, two tests). Whitespace-only first block still gets a separator; cosmetic, accepted.
5. Overlong docstring line: fixed, text rewrapped.
6. Follow-up task: filed and prioritized. Manual test on hub 8123 still not done (instructed); non-blocking.

## ADR 0044 amendment
Matches the code: `<doc>` then `<section_id>` each on its own line, then text; block-start rule; `REPLY_BLOCK_SEPARATOR` is a blank line (`\n\n`); newline-at-join exception; `text_end.content` unused; status unchanged.

## Non-blocking notes
- Case `no-event-between-deltas` ("first.I posted") is the documented fragment-join behaviour; it relies on pi always emitting `text_end`/`text_start` per block (documented in pi docs/json.md).
- The "fail without fix" claim was not re-run by this review.
- The follow-up task has no `severity` issue; fine at `low`.
