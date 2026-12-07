# Code review 1 - post-pi-thinking-before-reply (3088bfd), per agents/REVIEW_CODE.md

Verdict: CHANGES REQUESTED

## Checks
- No new `#` comments in the diff. New docstrings in `base.py`, `pi_rpc.py` module docstring and `daemon.py` module docstring describe behavior, same style as existing ones.
- No private cross-module imports: `pi_rpc.py` imports `ThinkingPoster` from `bridges.base` (public). `daemon.py` uses only the `post_thinking` parameter.
- Test names: new `pi_rpc` tests use the `test_adr_0047_` prefix. The file names (`test_pi_rpc.py`, `test_daemon.py`) follow the module, not an ADR (existing repo convention).

## Findings
1. (medium) agents/architecture.md has no entry for ADR 0047 (list jumps 45 -> 48), so the Proposed amendment and the implementation flag are not reflected. Add the entry with `Accepted, Implemented` plus `amended 2026-12-06 (Proposed): ...`, as done for 0052. This gap exists before this commit, but the amendment makes it matter.
2. (low) agents/coop-api.md does not document the `kind` field of `POST /api/reply` (ADR 0047). The `rg` over the file finds only search `kind`. Pre-existing gap; add one line if the doc is meant to cover the endpoint.
3. (low) Magic strings in `pi_rpc.py` `_collect_reply`: `"toolCall"`, `"name"`, `"arguments"` are literals, and `(assistant_event.get("toolCall") or {})` is evaluated twice. Name constants (e.g. `TOOL_CALL_FIELD`, `TOOL_NAME_FIELD`, `TOOL_ARGUMENTS_FIELD`) beside `TOOL_CALL_END_EVENT_TYPE`, and move the condition into a small helper such as `_completes_reply_call(assistant_event)`. The `elif` condition is now long and hard to read.
4. (low) Line too long: `elif event_type == "tool_execution_start" and _is_reply_call(event.get("toolName"), event.get("args")):` (over 100 chars) and the daemon module docstring line "complete, before pi runs it), and marks the comment `answered`. Pi sends the `comment_id` ...". Reflow.
5. (low) `_is_reply_call(tool_name: Any, arguments: Any)` takes untyped pieces from two event shapes; fine, but the lambda in `daemon.py` could be a named method `_post_thinking_reply(doc, section_id)` for readability (CONTEXT.md term: thinking reply).
6. (low) CONTEXT.md: no term for "thinking reply" or "hand over"; the new docs use "hand over" and `ThinkingPoster`. Add the term if CONTEXT.md defines reply kinds (it has no `thinking` entry now).
