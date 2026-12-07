# Code review 1: share-escape-html-between-pages (commit 919e26c), per agents/REVIEW_CODE.md

- Comments in code: `escape-html.js` has none. Tests have none. The doc.html changelog comment is the established template-version log. OK.
- Magic constants: `HTML_ESCAPES` is a named table; the test uses named constants. OK.
- agents/coop-api.md: no API change (static file under the existing mount). In sync.
- agents/architecture.md flags: no ADR change. In sync. `agents/ui-inventory.md` does not list the new script (low; add next to purify.min.js).
- Test file names vs ADR: `tests/test_shared_escape_html.py` has no ADR number although the commit is tagged ADR 0051; UI tests use `test_0051_*`. Low: consider `test_0051_shared_escape_html.py`.

XSS pattern (ADR 0051): escaping logic identical to before (same five characters, same null handling, String coercion). Escaping stays at the point of insertion; no new sink. Verified in Chromium with hostile titles (script, img onerror, quotes, ampersand) on list, archive and doc page: rendered as text, no flag set.

Serving: `app.mount("/_template", StaticFiles(directory=TEMPLATE_DIR))` is registered before the routes_docs catch-all, so the file is served (test_shared_script_is_served passes; fetched in a real browser too). In sensitive mode `/_template/` is excluded from no-store; the file holds no data. OK.

doc.html delivery: served only by `serve_doc_html`, live from `_template/doc.html` on each request; a per-doc `doc.html` on disk is never read. A doc copy cannot carry an old inline `escapeHtml`; all docs get the new script on next load. The script tag is in `<head>`, synchronous, same origin, before any inline script call (calls happen at render time). Same pattern as the existing `/_template/vendor/purify.min.js`.

Failure mode (checked): if `/_template/escape-html.js` fails while the HTML loads (request aborted), the doc page logs `ReferenceError: escapeHtml is not defined` and sections fail to render; the list page logs the same and shows no cards. Before, the pages were self-contained. Risk is low: same server as the page, and the doc page already depends the same way on purify.min.js. file:// or offline-without-hub was never supported (absolute `/_template/...` and CDN scripts already break it). No change requested.

Verdict: APPROVED
