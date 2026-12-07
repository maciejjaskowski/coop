---
ui_principle: No lost communication
adr: [adr/0044-pi-rpc-bridge-redispatch.md]
findings: []
severity: medium
---

# Harden the curl fail flag check for Pi's own reply

## Problem
`scripts/bridges/pi_rpc.py` counts a reply call as posted when its `bash` command mentions `/api/reply`, carries curl's `-f`/`--fail`/`--fail-with-body` and ends without `isError`. The check has holes (found in the review of `check-http-status-of-pi-own-reply-post`):
- `curl -f ... || true` and `curl -f ... | jq` (no pipefail) exit 0 after a failed POST, so a lost answer counts as posted.
- `curl http://x/api/reply | grep -f pat` and `-d 'a -f b'` match the flag pattern, so a call without curl's flag counts as posted.
- The new guard test in `scripts/bridges/test_daemon.py` uses the default `FakeBridge`, which never sets `own_reply_next`. It passes with or without the fix.

## Acceptance criteria
- [ ] A reply command that hides curl's exit code (`|| true`, a pipe without `pipefail`) is not counted as posted.
- [ ] A `-f` that belongs to another command or sits inside a quoted argument is not counted.
- [ ] The daemon guard test fails when the flag check is removed.
- [ ] `scripts/bridges/pi_skill_prompt.md` tells Pi not to hide the curl exit code. ADR 0044 amendment stays Proposed.

## Test plan
- `scripts/bridges/test_pi_rpc.py`: one case per hole above.
- `scripts/bridges/test_daemon.py`: guard test with a bridge whose own reply has no fail flag; mutation (flag check removed) fails it.

## Implementation
- `scripts/bridges/pi_rpc.py`: `_is_reply_call` now tokenises the bash command with `shlex` (newline and `();<>|&` as separators). It counts the call only when a `curl` segment (split at `|` and `&&`) has `/api/reply` and its own `-f`/`--fail`/`--fail-with-body` token. `||`, `;`, `&`, a newline, or a `|` without a `pipefail` token disqualify it; an unparsable command is not counted. A `-f` inside a quoted argument is one token, so it never matches.
- `scripts/bridges/pi_skill_prompt.md`: tells Pi not to hide curl's exit code. No ADR edited (the ADR 0044 amendment stays Proposed, untouched).
- Tests: `scripts/bridges/test_pi_rpc.py` has one case per hole plus two positive cases (pipe with `set -o pipefail &&`, `cd .. && curl -f`). `scripts/bridges/test_daemon.py` guard test now uses a real `PiRpcBridge` with a scripted Pi that posts without `-f`.
- Run: `scripts/bridges` 76 passed; `pytest -q -p no:tach --ignore=tests/ui` 361 passed.
- Mutation (git archive copy, deleted after): flag check removed -> daemon guard test and 2 pi_rpc cases fail; operator/pipe check removed -> 4 hiding-case tests fail.

Open questions / limitations:
- `pipefail` is detected as a bare token anywhere in the command; a later `set +o pipefail` would fool it.
- Wrappers such as `if`, `!`, subshells or `bash -c '...'` are not parsed.
- The fail-flag pattern matches any short-option cluster containing lowercase `f`, so an option value like `-d -f` would also match.

### Rework 1
- `|&` is a pipe (`PIPE_OPERATORS`); a pipe needs the command to start with `set -o pipefail &&` (`PIPEFAIL_PREFIX`). `pi_skill_prompt.md` now says exactly that, so prompt and code agree. A bare word `pipefail` as an argument, or `set -o pipefail;`, no longer counts.
- Backslash-newline continuations are joined before lexing; a trailing newline on an operator token (`&&\n`) is dropped, so multi-line curl calls are accepted.
- A flag-like token right after a value-taking option (`CURL_VALUE_OPTIONS`, e.g. `-d -f`, `-H -f`) is not the fail flag.
- Segment splitting moved to `_split_segments`; module docstring sentence split.
- Tests: 10 new cases in `test_pi_rpc.py` (`|&`, pipefail variants, continuation, `&&` newline, echo/grep carrying `/api/reply` and `-f` that kills the `CURL_COMMAND_NAME` mutant, `-d -f`, `-H -f`).
- Run: `scripts/bridges` 86 passed; `pytest -q -p no:tach --ignore=tests/ui` full suite 361 passed.

## Review
Round 1 (commit 53c1b33): feature CHANGES REQUESTED, code CHANGES REQUESTED. Blockers: `|&` accepted as a fail-safe pipe (false accept), backslash-newline continuation rejected (false reject), and the skill prompt did not match the code about `pipefail`.
Round 2 (commit c04211b, merge 59d8a9e in between): feature APPROVED, code APPROVED, UI N/A (bridge only). Fixes: `PIPE_OPERATORS` covers `|&`; backslash-newline is handled; the prompt and code both require the command to start with `set -o pipefail && curl ...`; value options (`-d -f`, `-H -f`) no longer count as the fail flag. Reports in `tasks/done/harden-curl-fail-flag-check-in-pi-own-reply/reviews/`.
Evidence: about 65 command shapes probed, 0 mismatches; 5 mutants killed; `scripts/bridges` 86 passed; full suite 361 passed.
Known limits (accepted, all fall back to the bridge posting the reply, so no loss): `set +o pipefail` after the prefix is not detected; wrappers (`bash -c`, `if`, `!`, env prefix, `command curl`) are rejected conservatively; the `CURL_VALUE_OPTIONS` list is not exhaustive (for example `--cookie -f`).
