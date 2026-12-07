---
ui_principle: No surprises
adr: [adr/0051-sanitize-rendered-markdown.md]
findings: []
severity: low
---

# Style the 404 page for the other unknown-slug routes

## Problem
Follow-up from the review of `style-404-page-for-unknown-doc-slug`.

`/<slug>/doc.html` now returns an HTML 404 page. These paths still return raw JSON `{"error":"not found"}` in a browser: `/<slug>/`, `/<slug>`, `/<slug>/state.json`, `/<slug>/doc.html/`. They go through the catch-all route.

## Scope
- Return the same HTML 404 page (`_template/not-found.html`) from the catch-all for a browser GET outside `/api/`.
- The JSON error stays for API routes and for non-browser requests.

## Acceptance criteria
- [ ] A browser that opens any of the four paths for an unknown slug sees the page with the link to the doc list.
- [ ] The status code stays 404.
- [ ] `/api/` routes still return JSON.

## Test plan
- Backend suite: request each of the four paths with `Accept: text/html`; assert status 404 and the link in the body. Request with no HTML accept header; assert JSON.

## Implementation
- `routes_docs.py`: the catch-all `serve_doc_asset` now calls `asset_not_found`. It returns the `_template/not-found.html` page (404) when the request `Accept` header contains `text/html` and the path is outside `api/`. Otherwise it keeps the JSON error.
- The page does not contain the requested slug, so no escaping is needed (ADR 0051).
- `agents/coop-api.md` updated.
- Tests: `tests/test_style_404_for_other_unknown_slug_routes.py` (four paths with and without `Accept: text/html`; `/api/` path with browser Accept stays JSON). Full backend suite: 370 passed.
- No template or UI change.

## Review
Feature review 1: APPROVED. Code review 1: APPROVED (non-blocking remarks). UI review: N/A (no template or UI change). Reports in `tasks/done/style-404-for-other-unknown-slug-routes/reviews/`.
Evidence: backend 370 passed; four unknown-slug paths return the HTML 404 with the doc-list link for `Accept: text/html`, JSON otherwise; `/api/` routes stay JSON.
Non-blocking notes: test file name carries no ADR number; `API_PATH_PREFIX` duplicates "api" in `RESERVED_SLUGS`; the "not found" JSON body is duplicated; `/api` without a trailing slash gets HTML; the `Accept` substring match is case-sensitive (`text/html;q=0` gives HTML, `TEXT/HTML` gives JSON); no test for a valid doc with a missing asset. Follow-up: `tighten-html-accept-match-in-unknown-route-404` (in `tasks/todo`).
