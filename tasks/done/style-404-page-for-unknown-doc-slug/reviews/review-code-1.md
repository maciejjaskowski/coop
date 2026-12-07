# Code review, round 1: style-404-page-for-unknown-doc-slug (commit bdac3e1)

Rules: `agents/REVIEW_CODE.md`, `agents/TESTING.md`.

1. Comments: the new code (`doc_not_found_page`, `NOT_FOUND_PAGE_FILE`, tests, template) adds no comment. Pass.
2. Magic constants:
   - (blocking) `HTMLResponse(page, status_code=404)` in `doc_not_found_page` uses the literal `404`. Name it (for example `NOT_FOUND_STATUS_CODE = 404`, or `http.HTTPStatus.NOT_FOUND`). The file already has literal 404 in other places, but new code must not add one.
   - Tests use the literal `404` in four assertions. Name it once (`NOT_FOUND_STATUS = 404`) like `HTML_CONTENT_TYPE`.
   - `"doc.html"` is still a literal in `serve_doc_html` (pre-existing, not from this diff). Optional.
   - Template link `href="/"` is the doc-list path; acceptable in a static page. `NOT_FOUND_PAGE_FILE`, `DOC_LIST_LINK`, `UNKNOWN_SLUG`, `INVALID_SLUGS` are named. Pass.
3. Docs sync: `agents/coop-api.md` is updated and matches code. `agents/architecture.md` has no flag for this. `agents/ui-inventory.md` lists every page (`index.html`, `archive.html`, `doc.html`); the new page `_template/not-found.html` is a new UI surface and is not in it (non-blocking, add a short section: heading, 404 label, link to `/`).
4. Test naming: `tests/test_style_404_page_for_unknown_doc_slug.py` is named after the task, not an ADR. The task has `adr: [adr/0051-...]` but the file does not carry 0051. TESTING.md wants ADR-based names; many recent tests use task names, so non-blocking. If the orchestrator wants ADR link, add the ADR reference in the test module name or docstring-free naming per policy.
5. Edited existing test: `test_doc_html_404s_for_unknown_slug` lost `response.json() == {...}` and now only asserts 404. It stays meaningful (status), and the new file covers the body. Acceptable, but a stronger edit would assert the HTML content type.
6. (blocking) `test_requested_slug_is_not_reflected_in_page` is vacuous: the slug contains `/`, so the request goes to the catch-all, not to the new code. Mutation "append slug to page" survives (12 passed). Use a slash-free hostile slug such as `%3Cscript%3Ex`. See feature review finding 1.
7. Duplication: `doc_not_found_page()` is used for both branches; good. Reads the template from disk per request, same as `doc.html`; consistent. Test speed: new tests under 0.1 s.
8. Suite: 355 passed, 1 skipped.

Verdict: CHANGES REQUESTED
