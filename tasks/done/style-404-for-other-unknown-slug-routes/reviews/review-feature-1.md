# Feature review 1 - style-404-for-other-unknown-slug-routes (addabca)

Verdict: APPROVED

## Acceptance criteria
- [x] Browser (Accept: text/html) on `/<slug>/`, `/<slug>`, `/<slug>/state.json`, `/<slug>/doc.html/` for an unknown slug gets the styled page with the `<a href="/"` link. Verified by tests and by probe.
- [x] Status stays 404 (HTML and JSON).
- [x] `/api/...` returns JSON even with a browser Accept (`/api/x`, `/api/`).
- [x] No HTML Accept or `*/*` gives JSON `{"error": "not found"}`.
- Backend suite: 370 passed (`pytest -q -p no:tach --ignore=tests/ui`).

## XSS
Page is the static `_template/not-found.html`; the slug is never echoed. Probes with `%3Cscript%3E`, `%00`, `..%2F` paths: no reflection. OK.

## Edge-case probes (in-process TestClient)
- `*/*`, none: JSON. OK.
- `text/html;q=0.1`: HTML (acceptable, client lists HTML).
- `text/html;q=0`: HTML (client refused HTML; minor, substring match).
- `TEXT/HTML` (upper case): JSON (media types are case-insensitive; minor).
- `/api` exactly (no slash): HTML page (prefix is `api/`; `/api` is a reserved slug, so JSON may be better). Minor.
- `/API/x`: HTML (no such route, fine).
- HEAD: 405 for the catch-all (unchanged, not a regression).
- Valid doc with missing asset (`/<slug>/missing.png`) and existing doc `/<slug>/`, `/<slug>`: HTML 404 when Accept has text/html. The task says "unknown-slug routes"; an existing doc's missing asset also gets the page. Browser navigation to it gets the page, image loads send `image/*` and keep JSON. Acceptable, but not covered by a test.
- `/favicon.ico`, `/index.html`: still 200.

## Non-blocking notes
- `/api` exact path and `q=0` are small gaps; task did not require them.
