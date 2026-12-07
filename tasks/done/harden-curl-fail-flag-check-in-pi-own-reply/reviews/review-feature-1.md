# Feature review 1 - harden-curl-fail-flag-check-in-pi-own-reply (tip 59d8a9e)

Verdict: CHANGES REQUESTED

UI: N/A (bridge only).

## Criteria
- Hide exit code (`|| true`, pipe w/o pipefail) not counted: MET, tests present, mutation-checked (pipe, `||`/`;`/newline mutants fail tests).
- `-f` of another command / in quoted arg not counted: MET for the listed shapes (`| grep -f pat`, `-d 'a -f b'`). Note: the grep case is rejected by the pipe rule, not by the per-segment logic, so it does not isolate the segment code.
- Daemon guard test fails when flag check removed: MET (verified by mutation: `return posts_reply` fails test_daemon guard + 2 pi_rpc cases).
- Skill prompt tells Pi not to hide exit code; ADR stays Proposed: MET in text, but the guidance is inconsistent with the code (see 2).

## Bypass probe (~70 shapes, run against `_is_reply_call`)
Correctly accepted: `curl -sf|-fsS|-s -f|--fail|--fail-with-body -X POST .../api/reply`, flag after URL, `-d @file`, `-d '{"t":"a | b"}'` (operators inside quotes), `&& echo ok`, `2>&1`, `>/dev/null`, `>> log`, `set -o pipefail && curl -f ... | tee`, `cd /tmp && curl -f`, `"$HUB/api/reply"`.
Correctly rejected: `|| true`, `|| echo`, `; true`, `&`, `| jq`, `| cat`, `2>&1 | tee`, `| grep -f`, no-`-f` calls, `-d 'a -f b'`, `--data-urlencode 'a=-f'`, `set -e; curl -f` (conservative), unquoted `?x=1&y=2`, `if/!`, `$(...)`, `bash -c`, env prefix, `command curl`, `/usr/bin/curl`, `timeout/sudo curl`, `time curl`, heredoc, `cat f | curl -d @-` (all conservative: falls back to bridge posting, no loss).

### FALSE ACCEPTS (failed POST counted as posted)
1. IMPORTANT: `curl -sf -X POST .../api/reply -d '{}' |& cat` is ACCEPTED. shlex yields the token `|&`, which is neither `|` nor in the hiding set, so the pipe is invisible and the exit code of `cat` hides curl's failure. Needs `|&` handling (treat as pipe).
2. Minor: bare word `pipefail` anywhere satisfies the pipefail test: `curl -f .../api/reply -d x | tee o -d pipefail` and `echo pipefail | curl -f ... | cat` are accepted. Contrived; a real `set -o pipefail` check (`-o`, `pipefail` adjacent, preceded by `set`) would close it.
3. Minor (implementer's known limit): `set +o pipefail`; also `-d -f`, `-H -f`, `-ufoo` (value starting with `-` and containing `f`) accepted as fail flag.

### FALSE REJECTS of normal Pi calls
4. IMPORTANT: the standard multi-line form with line continuations is rejected:
   `curl -sf -X POST http://h/api/reply \` newline `  -H 'a: b' \` newline `  -d '{}'`.
   With whitespace before the backslash, the lexer returns a bare `"\n"` token, which is in `EXIT_CODE_HIDING_OPERATORS`. (When the backslash touches the previous token, `"{}"+"\n"` is glued and it is accepted - so behaviour depends on spacing.) This is a very common LLM shape and silently falls back to the bridge-posted text (answer duplicated or replaced by closing text). No test covers it.
5. IMPORTANT (docs vs code): the prompt says "no pipe unless you run `set -o pipefail` first" and "no `;` or newline followed by another command". A Pi that obeys "set -o pipefail" on its own line or after `;` is REJECTED (`set -o pipefail; curl -f ... | jq .` and `set -o pipefail\ncurl -f ...` both rejected). Only `set -o pipefail && curl ...` works. Prompt must say `&&` explicitly, or the code must accept a leading `set -o pipefail` statement.
6. Minor: `curl -f ... &&` followed by newline yields token `&&\n`, not split as `&&`; `echo x &&\n curl -f ...` is rejected.
7. Minor: `-d @-` with a heredoc, or `cat body | curl ... -d @-` are rejected (acceptable, conservative, but not mentioned in the prompt).

## Limitations judged
- `set +o pipefail`: acceptable (adversarial only).
- wrappers not parsed (`bash -c`, `if`, `!`, subshell, env prefix, `command`): acceptable, fail-safe direction (bridge posts text itself). Should be named in the prompt only if Pi uses them; low priority.
- `-f` inside short clusters/values: acceptable for clusters; the `-d -f` value case is a rare false accept. OK.

## Tests
- `scripts/bridges` 76 passed; `pytest -q -p no:tach --ignore=tests/ui` 361 passed.
- Mutation on git-archive copy (deleted): remove fail flag -> 3 fail; drop pipe check -> 1; drop hiding operators -> 3; drop unparsable guard -> 2; pipefail always true -> 1. SURVIVORS: removing `segment[0] != CURL_COMMAND_NAME` (76 pass) - no test where a non-curl command in a `&&` chain carries `/api/reply` and `-f` (e.g. `cd x && grep -f p /api/reply`); and `segment[1:]` -> `segment` (equivalent mutant, harmless).
- Missing tests: `|&`, backslash-continuation, `set -o pipefail` then `;`/newline, a pipe+pipefail case for `grep -f` that isolates the segment logic.

## Docs
ADR 0044 amendment (Proposed) still says only "carries that flag"; it does not mention the exit-code-hiding rule. Task said ADR stays untouched, so acceptable, but flag for the amendment owner. agents/coop-api.md and agents/architecture.md do not mention this behaviour: in sync.

## Required changes
1. Treat `|&` as a pipe (false accept 1).
2. Accept backslash-newline continuation (false reject 4) with a test.
3. Make prompt and code agree on `set -o pipefail` (item 5), with a test.
4. Add a test that kills the `CURL_COMMAND_NAME` survivor.
