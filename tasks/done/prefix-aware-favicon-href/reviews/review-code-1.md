# Code review 1: prefix-aware-favicon-href (commit d3189ff)

Verdict: PASS with 2 low findings. Tests: test_favicon.py 9 passed (UI, real Chrome, one file).

## Checks
- Code comments: none in the three head scripts or in tests. Template change adds v92 history entry inside the existing version-history comment (allowed). OK.
- Magic constants: `PAGE_FILE_SUFFIX` and `FAVICON_ROUTE` named in the scripts; test uses `PATH_PREFIX`, `PREFIXED_PAGES`, `FAVICON_PATH`. The page-file list duplicates the hub routes (routes_docs.py) but is not configurable; config.yaml does not fit a static head script. OK.
- Docs: agents/ui-inventory.md and agents/architecture.md (favicon config line) updated and match the code. agents/coop-api.md: no API change, not affected. OK.
- Test naming: `test_favicon.py` has no ADR number; acceptable because task is `adr: none`.
- `Hub.start(served_app=app)` in tests/ui/conftest.py: default keeps all other callers unchanged. OK.
- XSS/DOM safety: script reads only `location.pathname` and writes it to `link.href` (not innerHTML). A javascript: URL is impossible because the value always starts with the path and ends in /favicon.ico. `document.querySelector` target exists (link is before the script). OK.
- Red-first: new test run against `git archive HEAD~1` sources plus new test and conftest: 3 failed (all 3 pages). Green on HEAD. OK.
- Mutation (on $TMPDIR copy of `git archive HEAD`, worktree untouched): removed `\/archive\.html` alternative from archive.html: 1 failed, 2 passed, so the archive case is covered. Worktree `git status` shows only the untracked review folder.

## Findings
1. (low) Three identical copies of the script (index.html, archive.html, _template/doc.html). Unavoidable (static pages with no shared head asset), but a fix to the regex needs three edits. A test already covers all three pages, which limits the risk.
2. (low) Regex alternation `\/archive` can match a prefix segment (see feature review finding 1). Not testable without redesign.
3. (info, non-blocking) Template version v92 vs the upgrade branch maximum mismatch, per task brief.
4. (info) Stray trailing space in the template history comment line.
