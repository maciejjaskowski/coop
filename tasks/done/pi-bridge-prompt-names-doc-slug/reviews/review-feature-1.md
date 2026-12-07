# Feature review 1: pi-bridge-prompt-names-doc-slug (HEAD 2920f8c)

Verdict: APPROVED (with non-blocking findings)

Full suite: 290 passed, 1 skipped, 7 failed (all tests/test_token_usage.py, sandbox only, as expected). The 5-fail-without-fix claim was not re-run: the sandbox blocked writes to scripts/bridges/pi_rpc.py. With the old module the new test file fails at import (REPLY_BLOCK_SEPARATOR), so the count depends on how the implementer stubbed it.

## Judgement
- Doc slug: `_send_locked` sends `<doc>{doc}</doc>\n<section_id>..</section_id>\n{text}`. Correct. Roundtrip tests assert the exact echoed message.
- pi_skill_prompt.md: consistent with the format.
- Reply joining: sound. pi docs (pi-coding-agent/docs/json.md) show real events `text_start`, `text_delta`, `text_end` per block as `message_update` records. Those fall through to `text_block_open = False`, so a new block always gets the separator (even with no tool call between), and consecutive deltas of one block stay joined. The "text_start unverified" open question is closed: it is documented.
- Delay: honest finding (no data, not reproduced). The follow-up (log send duration and time to first event) is right; also log time to the `response` record and to `agent_settled`, to separate spawn, provider and tool time.

## Findings
1. (non-blocking) The fake pi uses `tool_execution_start` between blocks, not the real `text_end`, `text_start` sequence. Add a test with the real sequence.
2. (non-blocking) `test_deltas_of_one_block_are_joined_without_separator` is weak and redundant with the exact-equality test.
3. (non-blocking) `text_end.content` is authoritative but ignored; consistent with existing flat concatenation.
4. (non-blocking) Separator is added even if a block starts with a newline or the first block was whitespace only; cosmetic.
5. (non-blocking) Module docstring has an overlong line in the edited paragraph.
6. (process) Manual test on hub 8123 not done (instructed). File the logging follow-up task in tasks/ so the third acceptance criterion is truly met.
