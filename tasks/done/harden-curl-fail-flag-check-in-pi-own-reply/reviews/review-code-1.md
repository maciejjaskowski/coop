# Code review 1 - harden-curl-fail-flag-check-in-pi-own-reply (tip 59d8a9e)

Verdict: CHANGES REQUESTED (same blockers as review-feature-1.md: `|&` false accept, backslash-newline false reject, prompt/code mismatch on pipefail)

## Checks
- Forbidden files: none in the diff (no todo.md, pi-bridge.pid, hub.pid, plan.md, .claude/settings.json, egg-info). Worktree clean.
- Comments: no `#` comments added. Module docstring of pi_rpc.py was extended with the new rule; the prose is long and nested in one run-on sentence ("...counts. It is followed by a `tool_execution_end`..."), reads awkwardly after the edit but matches existing docstring style. Non-blocking: split into two sentences.
- Magic constants: separators and operators are named module constants (`PIPE_OPERATOR`, `AND_OPERATOR`, `EXIT_CODE_HIDING_OPERATORS`, `SHELL_WHITESPACE`, `SHELL_PUNCTUATION`, `PIPEFAIL_OPTION`, `CURL_COMMAND_NAME`). Matches the existing style (`REPLY_ENDPOINT_PATH`, `SHELL_TOOL_NAME` are also in-module, not config.yaml); they are shell syntax, not tunables. Acceptable. Hardcoded `"\n"` literal appears only in the constant set.
- Private cross-module imports: none new. test_daemon.py imports public `PiRpcBridge`.
- Docs in sync: agents/coop-api.md and agents/architecture.md do not describe this; no drift. ADR 0044 amendment is not updated by design (stays Proposed) but does not mention the exit-code rule.
- Test file names: unchanged pre-existing `test_pi_rpc.py`/`test_daemon.py` (non-blocking).
- Tests: 76 bridge tests and 361 repo tests pass. Mutation results in review-feature-1.md (one survivor: curl-name check untested).

## Code findings
1. IMPORTANT: `|&` token not recognised (false accept). Fix: include `|&` in pipe handling.
2. IMPORTANT: `"\n"` token from backslash-newline continuation is treated as a command separator (false reject). Pre-process `\\\n` out of the command before lexing, or drop newline from `SHELL_PUNCTUATION` handling for that case.
3. `&&\n` token is not equal to `AND_OPERATOR`, so segments are not split there (minor, same root cause as 2).
4. Bare `pipefail` token is taken as proof of `set -o pipefail` anywhere, including as an argument or after the pipe (minor).
5. `_is_reply_call` builds segments inline with a mutable `segments: list[list[str]]` loop; a small `_split_segments` helper would read better (non-blocking).
6. Test gap: `CURL_COMMAND_NAME` check unasserted (survives mutation); the `grep -f` case is killed by the pipe rule, not by the segment rule.
7. Test style: `test_daemon.py` embeds a Pi script as a module-level string constant (`PI_POSTING_REPLY_WITHOUT_FAIL_FLAG`) with doubled escapes; acceptable, it exercises the real bridge, which is an improvement over FakeBridge.
