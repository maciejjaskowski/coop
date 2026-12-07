# Code review 1: i18n-locale-aware-formatting (commit 25068a7)

Verdict: CHANGES REQUESTED

Checks: no comments in new code (ok); new constants named (`MS_PER_SECOND`, `MINUTES_DISPLAY_DIGITS`, `LATENCY_SECONDS_FRACTION_DIGITS`) (ok); `agents/ui-inventory.md` and `agents/architecture.md` ADR 0054 line updated (ok; coop-api.md not affected); test names carry `adr_0054` and files are `test_0054_*` (ok).
Test runs (outside the sandbox): backend 503 passed; `scripts` 138 passed; `scripts/bridges` 102 passed; `tach check` ok; UI `test_0054_locale_aware_formatting.py` 7 passed.
Note: in the sandbox 7 backend tests and 1 scripts test fail on network; they pass unsandboxed.

Mutation checks (git archive copy, each run twice, mutation confirmed by grep):
- `formatTokens` back to `(n || 0).toLocaleString()`: scan test 1 FAILS (good).
- `timeHtml` passes `uiLanguage()` to `formatCommentTime`: scan test 2 PASSES (bad, survives).
- `bubble` side: same regex, same blind spot (by reading; same argument shape).
- `formatCommentTime(..., navigator.language)`: both scan tests pass (only UI tests can catch it).
- manual regex digit grouping instead of `formatNumber`: both scan tests pass.
- `Intl.NumberFormat("en", options)`: both scan tests pass.

Findings:
1. (Blocking) `RAW_LOCALE_ARGUMENT = formatCommentTime\([^)]*uiLanguage\(\)` can never match real code. `[^)]*` stops at the `)` of `new Date()`, so `formatCommentTime(iso, new Date(), uiLanguage())` is not found. The test passes for the wrong reason. Fix: use a pattern that crosses `new Date()`, for example `formatCommentTime\(.*uiLanguage\(\)` per line, or assert that every `formatCommentTime(` call line contains `catalogLanguage()`. Then redo the mutation (timeHtml and bubble) and show it fails.
2. (Low) Scan test 1 is a deny list of method names; it misses hand-made grouping and `Intl.*("en")`. Acceptable because UI tests cover those (the implementer's `Intl.NumberFormat("en")` mutation fails 4 of 7 UI tests), but say so in the test docstring or add `Intl.NumberFormat(` must be followed by `catalogLanguage()`.
3. (Low) `HEADER_END = "-->"` splits at the first `-->`; fine today, fragile if the header ever contains `-->` earlier. Name is ok.
4. (Info) Pre-existing magic `24 * 60` in `relativeTimeLabel` next to new constants; `HOURS_PER_DAY` exists. Not required here.
