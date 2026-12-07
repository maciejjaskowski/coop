# UI review 1: serve-a-favicon (HEAD 297b1e4)

Verdict: APPROVED (2 non-blocking findings)

Method: throwaway hub on port 8296 (temp data dir, stopped by PID 60169; hub 8161 untouched). Playwright with Chrome, 1440x900 and 375x800, pages: doc (/fav-doc/doc.html), hub home (/), archive (/archive).

## Results
- GET /favicon.ico: 200, image/svg+xml. Chrome loads it with no request failure.
- No failed requests and no 4xx/5xx responses on the 3 pages at both widths.
- Console: only the Tailwind CDN "should not be used in production" warning (pre-existing, unrelated). No errors.
- Icon legibility (screenshots/review-ui-icon-sizes.png): blue rounded square with white speech bubble. Readable at 16, 32, 64 px. On light and dark tab backgrounds contrast is good because the blue tile is opaque. The tile is clearly different from the default grey globe.
- Page screenshots: review-ui-{doc,home,archive}-{1440,375}.png. The tab icon is browser chrome, so it is not in headless captures. The icon proof is the size sheet.

## Findings (ranked)
1. Low. No `<link rel="icon">` in index.html, archive.html or _template/doc.html (rg and DOM query: zero icon links). Browsers fall back to origin-root /favicon.ico, so it works for sub-path pages (/fav-doc/doc.html) on the same origin. It breaks if the hub is served under a path prefix or reverse proxy, and /fav-doc/favicon.ico and /x/y/favicon.ico return 404. An explicit `<link rel="icon" type="image/svg+xml" href="/favicon.ico">` (or an absolute path to a `/favicon.svg` route) in the three pages would make it deterministic. Iframes (split-pane) do not set the tab icon, so the top-level page link is what counts.
2. Info. SVG is served from a `.ico` URL. Chrome and Firefox accept it by content type. Older Safari ignores SVG favicons, so it may show the default there. Acceptable for a local tool; a PNG fallback would cover it.

Not checked: real tab strip rendering (headless), Safari.
