# Feature review 1: serve-a-favicon (HEAD 297b1e4)

Verdict: APPROVED (two low-severity suggestions, none blocking)

## Acceptance criteria
- GET /favicon.ico returns 200 with an icon: MET. Live on throwaway hub 8295: `200`, `content-type: image/svg+xml`, 225 bytes, ETag and Last-Modified present.
- No 404 on fresh page load: MET by design. Pages have no `<link rel="icon">`, so the browser asks `/favicon.ico` and now gets 200. The 3 pages (hub `/`, `/archive`, doc page) loaded in headless Chrome. I could not capture console or network logs there. Playwright is not installed in this venv, so `tests/ui/test_favicon.py` skips here. The dev's screenshot evidence is in the task folder.
- Works offline: MET. Served from `favicon.svg` on disk, no CDN.

## Live checks
- Sensitive mode (default on): `/favicon.ico` has no `cache-control: no-store`. Other `/api/*` routes still get `no-store`. The exemption leaks nothing, because the file is static repo content.
- Reserved slug: `favicon.ico` is in RESERVED_SLUGS. Docs titled "favicon.ico", "favicon" and "Favicon.ico" gave slugs `favicon-ico`, `favicon`, `favicon-ico-2`. No collision with the route. `slugify` turns "." into "-", so no title can produce the slug `favicon.ico`. The entry is harmless defence in depth, like `index.html`. It does not cause the collision-free result.
- Split view: not exercised live. Split view is the same doc page and origin, and I found no extra icon request.

## Tests
- `.venv/bin/python -m pytest -q -p no:tach`: 310 passed, 1 skipped.
- Temp copy with the route renamed: `test_favicon_returns_200_with_svg_icon` fails. `test_favicon_is_not_marked_no_store...` still passes, because a 404 has no `no-store` either. It guards only the app.py exemption (not the route), which is acceptable. The UI tests did not run (no Playwright).

## Findings (ranked)
1. Low: SVG served at the `.ico` path with no `<link>`. Chrome and Firefox use the content-type, so they show the icon. Safari and older browsers may show no icon. Suggestion: add `<link rel="icon" type="image/svg+xml" href="/favicon.ico">` to the heads of `index.html`, `archive.html` and `_template/doc.html`, or serve a real `.ico`/PNG fallback. The template change needs a template version bump. Not required for the acceptance criteria.
2. Low: no `Cache-Control` header. Browsers use heuristic caching from Last-Modified, so a favicon refetch on every page is unlikely, but an explicit `max-age` would be cleaner.
3. Nit: the new docstring lines in `app.py` run past the line width. The `test_favicon_is_not_marked_no_store` name makes a weak claim for the 404 case, and the test could also assert status 200.

No source files were changed by this review. A temp copy under $TMPDIR was used for the mutation check. The throwaway hub was stopped by PID. Hub 8161 was untouched.
