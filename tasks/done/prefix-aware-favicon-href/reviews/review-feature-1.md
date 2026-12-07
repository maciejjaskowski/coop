# Feature review 1: prefix-aware-favicon-href (commit d3189ff)

Verdict: PASS (2 low, non-blocking notes)

## Acceptance criteria
- [x] Behind a path prefix the icon request reaches the hub favicon route. Real Chrome, Starlette Mount at /hubprefix, /a/b: href = `<prefix>/favicon.ico`, fetch 200 on hub root, /archive, /archive.html, /index.html, /<slug>/doc.html.
- [x] Without a prefix nothing changes. href stays `/favicon.ico` on /, /index.html, /archive, /archive.html, /<slug>/doc.html (also with ?x=1#h), status 200.

## Edge cases (real Chrome, throwaway hub on free port)
| Case | Result |
|---|---|
| no prefix, all 5 page URLs | /favicon.ico, 200 |
| prefix /hubprefix, with and without trailing slash | /hubprefix/favicon.ico, 200 |
| deep prefix /a/b | /a/b/favicon.ico, 200 |
| slug named `archive` (/archive/doc.html), with and without prefix | correct (/favicon.ico, /p/favicon.ico); first alternative wins |
| slug `index-html` | correct |
| file:// index.html, archive.html, _template/doc.html | file:///<repo>/favicon.ico (no hub, was broken before too) |
| hub root `//` | page does not load (hub 404, pre-existing), not caused by change |

## Findings
1. (low, non-blocking) A prefix whose last segment equals a page file is mis-stripped: hub root at `/team/archive/` gives `/team/favicon.ico` (404); `/index.html/` and `/x/doc.html/` likewise. The path is ambiguous with the archive page, so it cannot be fixed with `location.pathname` alone. The same prefixes already break the absolute `/api/...` fetches. Suggest documenting as a known limit.
2. (low, non-blocking) Other `/api/...` fetches stay absolute (documented in task and ui-inventory). In prefixed mode the pages show 404 console errors from those; only the icon is fixed. Out of scope, worth a follow-up task.
3. (info) A trailing space was added at the end of the v91 history comment line in `_template/doc.html` ("refreshes it. "). Harmless.
