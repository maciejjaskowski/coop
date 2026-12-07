# Code review 2: i18n-locale-aware-formatting (rework commit ff159df)

Verdict: APPROVED

Round-1 blocking finding 1 is fixed. `balanced_call_texts` finds each `formatCommentTime(` call with balanced parentheses (definition removed first). The test asserts exactly 2 calls, each with `catalogLanguage()` and none with `uiLanguage()`. The SHOULD change (`datumKey` and `actionsKey` use `catalogLanguage()`) is in place.

Mutation checks (git archive HEAD copy in a unique $TMPDIR dir, mutation confirmed by grep, each run twice, restored afterwards; base: 2 passed twice):
- (a) `uiLanguage()` in `timeHtml`: call-test FAILS both runs (killed).
- (b) `uiLanguage()` in the bubble call: call-test FAILS both runs (killed).
- (c) `formatTokens` back to `(n || 0).toLocaleString()`: deny-list test FAILS both runs (killed).
- (d) `navigator.language` as locale in `timeHtml`: call-test FAILS both runs (killed).
- (e) third call `formatCommentTime(iso, new Date(), uiLanguage())` added: call-test FAILS both runs (killed).
- (f) third call with no locale argument: call-test FAILS both runs (killed).

Test runs:
- backend `--ignore=tests/ui`: 503 passed (unsandboxed; in the sandbox the 7 `test_token_usage` network tests fail, as in round 1).
- `scripts`: 138 passed. `scripts/bridges`: 102 passed (sandbox). `tach check`: ok.
- Note: `scripts/bridges/test_pi_rpc.py::test_send_logs_durations_and_spawn_flag` failed once in a full unsandboxed `scripts` run and once alone, then passed in the next full run. It is timing-flaky. `scripts/` has no diff in this task, so it is unrelated.

Findings:
1. (Low, carried from round 1, not blocking) The deny-list test does not catch hand-made digit grouping or `Intl.NumberFormat("en", ...)`. UI tests cover this. A docstring line would help.
2. (Info) `EXPECTED_COMMENT_TIME_CALLS = 2` means a legitimate third call needs a constant bump. Acceptable and intentional.
3. (Info) `HEADER_END = "-->"` and the pre-existing `24 * 60` in `relativeTimeLabel` are unchanged from round 1; not required.
