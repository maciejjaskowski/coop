# Code review 2 - harden-curl-fail-flag-check-in-pi-own-reply (tip c04211b)

Verdict: APPROVED

## Checks
- Forbidden files: none in diff (diff touches pi_rpc.py, pi_skill_prompt.md, test_pi_rpc.py, task file). Worktree has only the untracked review dir.
- Comments: no `#` comments added.
- Magic constants: all named (`PIPE_OPERATORS`, `PIPEFAIL_PREFIX`, `LINE_CONTINUATION`, `CURL_VALUE_OPTIONS`, ...). `_split_segments` helper extracted (round 1 finding 5 done); docstring sentence split (done).
- Findings 1-4, 6 of round 1 resolved; finding 7 unchanged (acceptable).
- Minor, non-blocking: `_shell_tokens` line (`shlex.shlex(command.replace(...).strip(), ...)`) is long; `CURL_VALUE_OPTIONS` entries are packed several per line (formatter style). `_without_trailing_newline` returns "\n" unchanged for a bare newline token, so the hiding-operator check still works.
- Tests: 86 bridge / 361 repo passed. 5 mutants killed (CURL_COMMAND_NAME check, `|&`, PIPEFAIL_PREFIX, continuation replace, value-option check).
