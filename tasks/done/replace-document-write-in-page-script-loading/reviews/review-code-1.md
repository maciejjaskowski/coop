# Code review 1: replace-document-write-in-page-script-loading

Commit 675d436. Verdict: APPROVED

Checked against agents/REVIEW_CODE.md
- Comments: only the template history block (v109) was added in doc.html. No other comments in the diff or new tests.
- Magic constants: ids and routes are named (`PAGE_MAIN_SCRIPT_ID`); tests use named constants. Route literals in the 3 loader calls match existing practice.
- Docs: agents/ui-inventory.md updated (v109, text/plain main block, async=false). architecture.md, coop-api.md, tach.toml need no change (tach ok).
- Test names: no ADR, so task-named files are right.
- Static tests killed 3 of 4 mutants twice each; the 4th (drop PATH_PREFIX) is killed by the UI test twice.

Findings (non-blocking)
1. Loader code (`loadSharedScripts`, `runPageMainScript`, `PAGE_MAIN_SCRIPT_ID`) is repeated in 3 head scripts. Unavoidable (shared file cannot load itself); consider one test that asserts the 3 copies stay identical.
2. `tests/test_0051_shared_escape_html.py::test_each_page_loads_the_shared_script` now only checks the quoted URL appears anywhere in the page. Weaker, but the new static test covers the loader call form.
3. Untracked `shot/ shot-2/ shot-3/ shot-4/` dirs in the worktree root. Not committed; remove before merge.
