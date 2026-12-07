# Code review 2: pi-bridge-prompt-names-doc-slug (HEAD b23ee0a)

Verdict: APPROVED

Note: review-code-1.md does not exist in the worktree (only review-feature-1.md and review-feature-2.md). Round-1 findings could not be read; I checked the feature-review-1 findings that touch code instead, and re-ran the REVIEW_CODE.md checklist from scratch.

Tests: `uv run pytest scripts/bridges/test_pi_rpc.py` -> 22 passed. (The test file is scripts/bridges/test_pi_rpc.py, not tests/.)

## Feature-review-1 findings, now
1. Real text_start/text_end sequence test: FIXED (param `real-text-end-then-text-start`).
2. Weak deltas test: FIXED (removed; param `no-event-between-deltas` replaces it with exact equality).
3. text_end.content ignored: documented in ADR 0044 as a known limitation. OK.
4. Newline at join: FIXED (`_newline_at_join`, two params).
5. Overlong docstring line: FIXED (rewrapped).
6. Follow-up task filed (tasks/todo/log-pi-bridge-send-timing.md per notes).

## REVIEW_CODE.md checklist
- Comments: the diff adds no new `#` comments in code. Docstring text was edited and is accurate. Older comments in pi_rpc.py and the test file (for example the block above `thinking_chunks`, the roundtrip comments) predate this task; not blocking.
- Magic constants: message format is now `PROMPT_MESSAGE_TEMPLATE` and the join is `REPLY_BLOCK_SEPARATOR`, both named constants. Not in config.yaml, but they are protocol format, not tunables. Non-blocking.
- agents/coop-api.md and agents/architecture.md: grep shows no mention of the message format or separator; no sync needed. ADR 0044 amended and matches the code (doc tag, own lines, separator, newline exception, text_end unused). pi_skill_prompt.md matches the format.
- Private cross-file imports: none added (test imports REPLY_BLOCK_SEPARATOR, a public name).

## Code check
- `previous_event_was_text_delta` is reset every loop pass, including after thinking/other events: correct. `starts_new_block` needs prior text, so the first block gets no separator. Empty-delta edge: a first empty delta makes `text_chunks` non-empty, so a later new block gets a leading "\n\n"; cosmetic, non-blocking.
- Dead-code risk: `assistant_event` is now computed for every event, including non-message_update ones; harmless.

## Non-blocking suggestions
- Optional: in `_newline_at_join`, parameter names fine; no rename needed.
- Add `_scripted_pi` docstring-free helper naming is fine.
