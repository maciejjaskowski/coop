# Feature review 1: check-http-status-of-pi-own-reply-post (66cf42f)

## Does the approach satisfy the task
Yes. A `/api/reply` bash call counts as posted only if its command carries a curl fail flag and the call ends without `isError`. A call without the flag is not counted, so the daemon posts the final text (old path). ADR 0044 amendment names the chosen way (flag, not status read) and is marked Proposed.

## Flag check instead of the status: acceptable?
Yes, with known limits. With `-f`, curl exits 22 on HTTP >= 400, so bash returns a non-zero exit and Pi's tool end carries `isError` (the existing logic already relied on this for `failed-reply-call`; I did not run a live Pi to confirm that Pi maps a non-zero exit to `isError`, same assumption as before). So a failed POST with `-f` becomes "not posted" and the daemon posts the text. The flag check does not read the real status; it trusts the prompt contract. Residual holes (all rare, none a regression):
- `curl -sf ... || true`, or `curl -f ... | jq` without pipefail: exit is 0, so a failed POST is counted.
- Flag false positives: `curl http://x/api/reply | grep -f pat` and `-d 'a -f b'` match the regex (checked by hand). A command with `-f` in a quoted JSON value such as `-d '{"a":"-f"}'` does not match (quote precedes it).

## Variants tested against the regex (by hand)
`-sSf` yes; `--fail` yes; `--fail-with-body` yes (test); `-fsS` yes (test); `--fail-early` no (good, no false positive); `-F file=@a` no (capital F, good); `-L`, `-s -w` no; python/requests alternative no (never counted, so daemon posts; safe direction, but Pi using requests gets a duplicate-free but non-own answer, acceptable). Note `--fail-with-body` exits 22 as well, so valid.

## Tests
- Full suite: 349 passed, 1 skipped. scripts/bridges: 67 passed.
- Mutation on a git-archive copy: removing the flag check makes `test_reply_posted_by_pi_itself_is_reported[reply-call-without-fail-flag]` fail (1 failed, 66 passed). Good. (A second mutation, narrowing the regex to `--fail` only, did not apply because of a script error in my harness; not run.)
- Daemon guard test: it uses the default `FakeBridge`, which never sets `own_reply_next`, so it passes with or without the fix. It was not run red before the fix and cannot go red. It is a thin regression guard of the old path, not a proof of the new rule; the real proof is the pi_rpc unit test. Acceptable because the task's test plan asks for it and the daemon is unchanged, but it is weak. Optional follow-up only.
- No integration test with real Pi/curl against a failing hub (hubs 8161/8123 not touched by me).

Verdict: APPROVED
