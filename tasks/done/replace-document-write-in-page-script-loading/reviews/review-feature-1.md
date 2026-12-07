# Feature review 1: replace-document-write-in-page-script-loading

Commit 675d436 (template v109). Verdict: APPROVED

Checked
- No `document.write` left in index.html, archive.html, _template/doc.html, tests, src, scripts (grep).
- Order kept: index/archive page-messages.js then escape-html.js; doc purify.min.js then escape-html.js. `async = false` keeps execution order; main script runs only after all shared scripts loaded.
- PATH_PREFIX applied in loader (`script.src = PATH_PREFIX + route`). UI test behind `/hubprefix` on all 3 pages: 4 passed (order, zero document.write calls, no >=400 response, no console error, escapeHtml defined).
- Mutants (copy of 675d436): re-add document.write, swap order, async=true each fail 2 of 2 on static tests. Drop PATH_PREFIX survives static tests (expected) and is killed by the UI test (4 failed, 2 of 2).
- Counts: backend 504 = 497 passed + 7 test_token_usage (sandbox noise); scripts 149 + 1 sandbox bind failure (test_free_port); bridges 110; tach ok.

Findings (non-blocking)
1. If a shared script fails to load, the main script never runs and the page stays blank with only an unhandled rejection. Before, the main script ran and threw on the missing global. Equivalent outcome, acceptable; the limit is documented in the task.
2. Main script now runs after a network round trip. No page uses DOMContentLoaded/load listeners (grep), so no regression found.
