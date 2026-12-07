# Code review 1 - style-404-for-other-unknown-slug-routes (addabca)

Verdict: APPROVED (non-blocking remarks)

## Checklist
- Comments: the diff adds none. Pre-existing comments in `serve_doc_asset` untouched.
- Magic constants: new `API_PATH_PREFIX = "api/"` and `HTML_MEDIA_TYPE = "text/html"` are named module constants, same style as `NOT_FOUND_STATUS_CODE`, `RESERVED_SLUGS`. They are protocol facts, not tunables, so config.yaml is not needed. Remaining literals: header name `"accept"` and the pre-existing `"not found"` JSON body (now duplicated once; could be a constant). Remark: `API_PATH_PREFIX` ("api/") duplicates the meaning of the reserved slug `"api"` in `RESERVED_SLUGS`; consider deriving it from one source.
- Cross-module private use: none. Test imports public `NOT_FOUND_STATUS_CODE`.
- docs: `agents/coop-api.md` updated and matches code (four paths, outside `/api/`, `Accept: text/html`, JSON otherwise). It does not say the match is a substring test or that a missing asset of an existing doc also gets the page. `agents/architecture.md` flags: not affected.
- Forbidden files: commit touches only coop-api.md, routes_docs.py, the task file, one test. No template/UI change. UI review N/A.
- Naming: `asset_not_found(request, full_path)` is clear; `wants_html` is clear.

## Test file naming (TESTING.md: files named after ADRs, name or docstring cites ADR)
`tests/test_style_404_for_other_unknown_slug_routes.py` has no ADR number and no test cites an ADR (task ADR: 0051). It follows the sibling `test_style_404_page_for_unknown_doc_slug.py` (also task-named, no ADR) but still breaks the rule. Suggest rename to `test_0051_...` and cite "ADR 0051" in test names, or fix both files in one follow-up. Non-blocking (existing convention is mixed: `test_0051_*` and task-named files both exist).

## Code remarks (non-blocking)
- Accept check is a case-sensitive substring: `TEXT/HTML` misses, `text/html;q=0` matches. Parse the Accept header properly if it matters.
- `/api` (no slash) is served the HTML page.
- Missing test: valid doc with missing asset, HTML Accept.

## Tests
`.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`: 370 passed. No mutation checks run (change is two small branches, covered by 9 parametrised tests).
