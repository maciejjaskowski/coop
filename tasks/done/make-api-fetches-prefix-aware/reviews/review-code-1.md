# Code review 1: make-api-fetches-prefix-aware (agents/REVIEW_CODE.md)

Verdict: APPROVED (1 should, 2 nit)

## Checklist
- Comments in code: none added. The only new comment text is the v103 entry in the template history block (allowed). The head script went from an IIFE to top-level `const`s; `PAGE_FILE_SUFFIX`, `FAVICON_ROUTE`, `PATH_PREFIX` are named, no inline comments.
- Magic constants: none new. The `/api/...` route strings were already literals in the pages, `data-route` values are route names. `FAILED_API_REQUEST_FLOOR = 400` in the test duplicates `ERROR_STATUS_FLOOR = 400` already defined at the top of `tests/ui/test_favicon.py` (nit 1).
- Docs in sync: `agents/ui-inventory.md` (favicon section) and `agents/architecture.md` (Configuration, favicon entry) both describe `PATH_PREFIX` and the extra scope. `agents/coop-api.md` is absent in this repo (task notes it). No implementation-flag change.
- Test names: task-named (`test_make_api_fetches_prefix_aware_...`); no ADR applies (`adr: none`). OK.
- Template version: v103 in `_template/doc.html`, upgrade (0d1cbae) is v102; history block entry present and in order.
- `tests/test_0051_shared_escape_html.py`: updated to the `document.write` form `<script src="${PATH_PREFIX}...">`; 4 pass.

## Mutation check
`git archive HEAD` copy in `$TMPDIR/mut`. Reverted `fetch(PATH_PREFIX + "/api/docs")` in `index.html` and `fetch(PATH_PREFIX + "/api/state?doc=")` in `_template/doc.html` to absolute. Result: 3 failed, 1 passed (landing test, doc test, and the list/archive test fail; archive page test still passes because the archive `/api/docs?archived=1` fetch was not mutated). Tests do catch an absolute fetch. Copy removed afterwards.

## Findings
1. (should) The head script is duplicated verbatim in three files (`PAGE_FILE_SUFFIX`, `FAVICON_ROUTE`, `PATH_PREFIX`, favicon line), as before. The shared `/_template/escape-html.js` cannot host it because the script tag itself needs `PATH_PREFIX`. Acceptable now; note it as debt (a bump in one file must be copied twice). No action required for this task.
2. (nit) Reuse `ERROR_STATUS_FLOOR` instead of the new `FAILED_API_REQUEST_FLOOR`, and `create_doc` could replace the inline `TestClient(app).post("/api/docs"...)` used by the older tests in the same file.
3. (nit) `assert failed_requests == []` after only two animation frames can miss late fetches (the pre-existing `/api/state` 404 for a fresh doc is not seen). Prefer waiting for a known late signal or `networkidle`.
