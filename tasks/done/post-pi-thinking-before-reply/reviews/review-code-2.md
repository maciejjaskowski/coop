# Code review 2 - post-pi-thinking-before-reply (d4c9bd3), per agents/REVIEW_CODE.md

Verdict: CHANGES REQUESTED (one low item)

## Checks
- No `#` comments added. No private cross-module imports (`ThinkingPoster` from `bridges.base`; `functools` stdlib).
- No magic constants: `TOOL_CALL_FIELD`, `TOOL_CALL_NAME_FIELD`, `TOOL_CALL_ARGUMENTS_FIELD` added beside `TOOL_CALL_END_EVENT_TYPE`. Log message is a literal, same as other log lines.
- Docs: `agents/coop-api.md` documents `kind`; `agents/architecture.md` has entry 47 (Accepted, Proposed amendment; no "Implemented" flag, consistent because the amendment is not accepted yet); CONTEXT.md has "Thinking reply"; ADR 0047 amended.
- New tests use the `test_adr_0047_` prefix. File names follow the module (repo convention).

## Round 1 findings
- C1 architecture entry: FIXED. C2 coop-api `kind`: FIXED. C3 constants and `_completes_reply_call`: FIXED. C5 named method `_post_thinking` (via `functools.partial`): FIXED. C6 CONTEXT.md term: FIXED.
- C4 overlong lines: PARTLY. The `elif` in `pi_rpc.py` is reflowed. The daemon module docstring was reflowed wrongly (finding 1).
- Accepted as pre-existing: `pi_rpc.py` line 171 (121), `daemon.py` lines 416 (101) and 447 (112).

## Findings
1. (low) `daemon.py` line 91 is 108 chars: "sends the `comment_id` it was given in its own `POST /api/reply`, which links its reply to the comment." The reflow left this long line and made the line before it short. Reflow the paragraph to under 100 chars.
2. (low) New test name in `test_daemon.py` line 220 is 115 chars. The file already has many lines over 100, so it is cosmetic; a shorter name such as `test_adr_0047_unhanded_thinking_is_posted_before_the_final_reply` fits.
3. (info) `except Exception` in `_hand_over_thinking` is broad but intended: any hub failure must not cut the turn. It is logged with `logger.error`.
