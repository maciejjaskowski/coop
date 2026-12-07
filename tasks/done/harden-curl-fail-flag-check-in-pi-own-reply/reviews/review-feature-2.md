# Feature review 2 - harden-curl-fail-flag-check-in-pi-own-reply (tip c04211b)

Verdict: APPROVED

UI: N/A (bridge only).

## Round 1 required items
1. `|&` as pipe: FIXED (`PIPE_OPERATORS`). `curl -sf .../api/reply |& cat` rejected; test present; mutant (drop `|&`) killed (1 fail).
2. Backslash-newline: FIXED. Multi-line curl with `\` continuations accepted, `&&\n` split. Mutant (drop continuation replace) killed.
3. Prompt vs code: FIXED. Prompt says the command must start with `set -o pipefail && curl ...`; code requires that exact prefix. `set -o pipefail;`, newline form, bare `pipefail` argument are rejected (conservative, matches prompt).
4. CURL_COMMAND_NAME survivor: KILLED (2 fail).
5. Tightening: `-d -f`, `-H -f` no longer count as fail flag; mutant (drop value-option check) killed (2 fail).

## Probe (~65 command shapes through `_is_reply_call`)
Re-ran the round 1 probe plus new shapes (`|&` with continuation, `&&` then newline, pipefail prefix plus `|| true`, `;`, non-fail curl, unterminated quote, empty, `echo -f URL`, `grep -f` after `&&`). 0 mismatches against expected accept/reject: no new false accepts, no new false rejects, no regressions.

## Tests
- `scripts/bridges`: 86 passed. Full `pytest -q -p no:tach --ignore=tests/ui`: 361 passed.
- Mutations on git-archive copy under $TMPDIR (deleted): all 5 killed.

## Non-blocking (stated limits)
`set +o pipefail`, wrappers (`bash -c`, `if`, `!`, env prefix), value-option list not exhaustive (e.g. `--cookie -f`).
