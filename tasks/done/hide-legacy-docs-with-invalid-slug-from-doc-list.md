---
ui_principle: No surprises
adr: [adr/0051-sanitize-rendered-markdown.md]
findings: []
severity: low
---

# Hide legacy docs with an invalid slug from the doc list

## Problem
Follow-up from the review of `harden-doc-page-placeholder-substitution`.

A legacy folder whose slug fails `[a-z0-9-]+` (for example `Legacy_Doc`) still shows in the doc list. When the user clicks it, the page shows raw 404 JSON.

## Scope
- Do not list a doc whose slug fails `DOC_SLUG_PATTERN`, or list it with a clear "cannot be opened" state.

## Acceptance criteria
- [ ] A doc with an invalid slug does not lead to a raw JSON page from the doc list.

## Test plan
- Backend suite: create a folder `Legacy_Doc` with `state.json`; assert the list response handles it as decided.

## Implementation
- Decision: a doc whose slug fails `DOC_SLUG_PATTERN` is not listed. `list_docs` in `src/interactive_docs/routes_docs.py` skips such folders, for both active and archived lists.
- Tests: `tests/test_0051_hide_legacy_docs_with_invalid_slug_from_doc_list.py` (active and archived `Legacy_Doc` hidden, valid doc still listed). Written first and seen failing.
- No UI change, so no screenshots. The doc list renders only what the API returns.

## Review
Round 1 (commit a754aab): feature APPROVED, UI N/A (backend only), code CHANGES REQUESTED (finding 1: `agents/coop-api.md` did not say that `GET /api/docs` omits folders with an invalid slug). Round 2 (commit be1c265, one docs line): code APPROVED (written by the orchestrator). Reports in `tasks/done/hide-legacy-docs-with-invalid-slug-from-doc-list/reviews/`.
Evidence: 2 backend tests in `tests/test_0051_hide_legacy_docs_with_invalid_slug_from_doc_list.py` pass; mutation (filter removed) fails both; backend suite 351 passed in the feature review.
Merge: `agents/coop-api.md` conflict with the new 404 page text resolved by keeping upgrade's text plus the "omits folders" line. Template not touched (stays v75).
Follow-ups: none.
