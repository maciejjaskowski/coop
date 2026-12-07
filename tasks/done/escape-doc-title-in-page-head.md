---
ui_principle: Safe rendering
adr: [0051]
findings: []
severity: medium
---

# Escape the document title in the page head

## Problem
`{{DOC_TITLE}}` is substituted raw into `<title>` and `<h1>` (`_template/doc.html` lines ~543 and ~574, `routes_docs.py` ~325). A document created with `POST /api/docs` and the title `<img src=x onerror=...>` runs script when the page opens.

## Evidence
- Seen by the UI reviewer of `sanitize-rendered-markdown` (note 1): flag `title` fired.

## Acceptance criteria
- [ ] The server HTML-escapes the doc title before it is substituted into `<title>` and `<h1>`.
- [ ] A hostile title shows as text and sets no window flag.
- [ ] A normal title (including `&` and quotes) shows correctly.

## Test plan
- Backend suite: render a doc page with a hostile title; assert the served HTML contains the escaped text and no raw `<img`.
- UI suite: open the page, assert no window flag and the `<h1>` text equals the title.

## Notes
- The attacker must be able to create a doc or set its title, so the risk is lower than for comments, but it is the same class of hole.

## Implementation
- `serve_doc_html` (`src/interactive_docs/routes_docs.py`) passes the title through `html.escape` before substituting `{{DOC_TITLE}}` into `<title>`, `#thread-bar-title` and `<h1>`. Template version 60 (changelog entry added; the entry avoids the literal placeholder, since the server replaces every occurrence).
- Docs synced: ADR 0051 (open item closed), `agents/coop-api.md`, `agents/ui-inventory.md`. No prd/CONTEXT/architecture change needed.
- Tests: `tests/test_escape_doc_title.py` (hostile title escaped in 3 places and no raw `<img`; `&`, quotes escaped exactly once). UI: two tests added to `tests/ui/test_0051_sanitized_markdown.py` (hostile title: no window flag, `<h1>` text and `document.title` equal the title, no `h1 img`; normal title with `&` and quotes). Screenshot: `tasks/done/escape-doc-title-in-page-head/after-normal-title.png`.
- Fail-without-fix proven by swapping `routes_docs.py` with the HEAD copy: both backend tests and the hostile-title UI test fail.
- Results: backend 299 passed, 1 skipped; UI file 10 passed.
- Open questions: none. Limitation: section tab titles in `onclick` strings stay open (ADR 0051). A title containing another placeholder such as `{{SENSITIVE_MODE}}` would still be substituted (not a script risk, escaping does not touch braces).

## Review
Round 1, three reviewers: feature APPROVED, code APPROVED, UI APPROVED. Only the UI report was on disk at merge time and is kept in `tasks/done/escape-doc-title-in-page-head/reviews/` (screenshots in `reviews/review-ui-screenshots-1/`); the feature and code reports were not saved.
- Non-blocking notes: section tab titles render unescaped client-side (`escape-section-tab-title-and-ids`); `DOC_SLUG` is substituted raw and the title is substituted before the other placeholders (`harden-doc-page-placeholder-substitution`).
- UI notes, now follow-ups: the doc list (`index.html`) and archive (`archive.html`) render `${d.title}` unescaped, a stored XSS on `/` (`escape-titles-in-doc-list-and-archive`); a long title overflows the page at 375 px and the doc list clips title and slug (`fix-long-title-overflow-and-doc-list-clipping`); a title whose slug exceeds the filename limit gives HTTP 500 on doc creation (`handle-overlong-slug-on-doc-creation`).
- Merged into `upgrade` without conflicts. Template version 60. Backend 299 passed, 1 skipped; UI file `tests/ui/test_0051_sanitized_markdown.py` 10 passed.
