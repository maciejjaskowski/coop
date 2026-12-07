# Code review 1: harden-i18n-format-scan-tests (commit 96909db)

Verdict: APPROVED

Checks: no code comments added (the header history block in the template is the existing version-history convention). Test names carry `_adr_0054`; file name matches ADR 0054. Template v112 header and history are present. `ui-inventory.md` is updated. No new magic values: the test constants are named. `agents/coop-api.md` and `architecture.md` flags are not affected (no API or flag change).

Runs:
- Backend `--ignore=tests/ui`: 546 passed. `tach check`: OK.
- UI file not run: 3 Playwright processes were already running (the rule allows the run only below 3). The change in `_template/doc.html` is a pure constant extraction with no behaviour change, and the implementer reports 7 UI tests passed.
- Mutations on a `git archive` copy in a unique `mktemp -d`, each confirmed by grep and run twice (base 5 passed, twice):
  - `Intl.NumberFormat("en"` instead of `catalogLanguage()`: 1 failed, both runs (killed).
  - `totalMinutes < 24 * 60` restored: 1 failed, both runs (killed).
  - `-->` inserted in the header: 5 passed, both runs (the intended survive case).
  - `Intl.NumberFormat(options.l || catalogLanguage(), ...)`: 1 failed, both runs (killed).

Findings:
1. (Low, not blocking) `HEADER_END` is the last `<meta charset="UTF-8">` through `rsplit`. If the same string ever appears again later in the template code (for example inside a JS string), the scan silently covers only the code after it. A stricter option is to split on the first occurrence after `HEADER_MARKER`, or to assert that the string occurs once. Today it occurs once (line 798).
2. (Info) `BARE_MINUTES_PER_DAY` catches only `24 * 60` and `60 * 24`. A form such as `1440` is not caught. Acceptable.
3. (Info) v112 may collide with branch task/make-old-marked-del-fallback-keep-single-tilde. Non-blocking; the merge agent renumbers.
