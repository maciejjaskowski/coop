---
ui_principle: No surprises
adr: [adr/0051-sanitize-rendered-markdown.md]
findings: []
severity: low
---

# Style the 404 page for an unknown or invalid doc slug

## Problem
Follow-up from the review of `harden-doc-page-placeholder-substitution`.

`GET /<slug>/doc.html` for an unknown slug, or a slug outside `[a-z0-9-]+`, returns raw JSON `{"error":"not found"}`. The user sees no way back to the doc list.

## Scope
- Return an HTML 404 page for a browser request on `/<slug>/doc.html`, with a link to the doc list.
- The JSON error stays for API routes.

## Acceptance criteria
- [ ] A browser that opens an unknown slug sees a page with a link to the doc list.
- [ ] The status code stays 404.

## Test plan
- Backend suite: request an unknown slug and an invalid slug; assert status 404 and the link in the body.

## Implementation
- New static page `_template/not-found.html` (Tailwind, same look as the doc list) with a "Back to all threads" link to `/`.
- `GET /<slug>/doc.html` returns it with status 404 for an unknown slug and for a slug outside `[a-z0-9-]+`. The page holds no request data, so nothing is reflected (ADR 0051 not at risk).
- API routes keep the JSON error. `agents/coop-api.md` updated.
- Tests: `tests/test_style_404_page_for_unknown_doc_slug.py` (unknown slug, invalid slugs, no reflection, API JSON kept); `tests/test_doc_html_template_copy.py` 404 test updated. Backend suite: 355 passed, 1 skipped.
- Screenshots: `screenshots/404-375.png`, `screenshots/404-1440.png`.
- Template version: `doc.html` is unchanged, so no bump.
- Known limitation: the page loads Tailwind from the CDN like the other pages.

### Rework round 1
- The no-reflection test now uses the slash-free slug `%3Cscript%3Ex`; mutation check (page appends the slug) fails it.
- Status code named `NOT_FOUND_STATUS_CODE` in `routes_docs.py`, used in tests.
- Back link is `min-h-11` (44 px) with a focus ring; UI test `tests/ui/test_style_404_page_for_unknown_doc_slug.py` checks height at 375.
- `agents/ui-inventory.md` lists the page (section 2b).
- Follow-up filed: `tasks/todo/style-404-for-other-unknown-slug-routes.md`.
- Screenshots 375/1440 retaken.


## Review
Round 1: CHANGES REQUESTED (vacuous no-reflection test, magic status code, 44 px touch target). Round 2 (commit e2efe59): feature APPROVED, code APPROVED, UI APPROVED. Reports in `tasks/done/style-404-page-for-unknown-doc-slug/reviews/`.
Evidence: backend 355 passed, 1 skipped; UI test `tests/ui/test_style_404_page_for_unknown_doc_slug.py` passed; mutation (page appends the slug) fails the no-reflection test; link 157x44 px at 375, 768 and 1440 px, no overflow, focus ring visible. Screenshots in `tasks/done/style-404-page-for-unknown-doc-slug/screenshots/`.
Non-blocking notes: test file names carry no ADR number; the page loads Tailwind from the CDN like the other pages. Follow-up: `style-404-for-other-unknown-slug-routes` (in `tasks/todo`).
