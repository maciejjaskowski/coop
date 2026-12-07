---
ui_principle: Polish
adr: []
findings: []
severity: low
---

# Serve a favicon (the browser requests /favicon.ico on every page and gets 404)

## Problem
Every page makes an automatic request for `/favicon.ico` and receives 404. It shows as a console error in every UI review and makes real console errors harder to see. No favicon exists, also on `master`.

## Evidence
- Reviewer notes in `sticky-thread-header-and-toc-scroll-spy` (implementation note and UI reviews).

## Acceptance criteria
- [x] `GET /favicon.ico` returns 200 with an icon (or the page declares an inline `<link rel="icon">` data URL so no request is made).
- [x] No 404 in the browser console on a fresh page load.
- [x] The icon works offline (served from the hub, not from a CDN).

## Test plan
- UI suite: load a page, assert no response with status 400 or above and no console error.

## Notes
- Smallest fix: inline SVG data URL in the template head.

## Implementation
What changed (backend only, no template change, so no template version bump):
- `favicon.svg` (repo root, next to `index.html`): small SVG speech-bubble icon.
- `src/interactive_docs/routes_docs.py`: new route `GET /favicon.ico` returns `favicon.svg` as `image/svg+xml` (constant `FAVICON_FILE_NAME`). `favicon.ico` is added to `RESERVED_SLUGS`.
- `src/interactive_docs/app.py`: `/favicon.ico` is excluded from the sensitive-mode `no-store` header (it is a shell asset, like `index.html`); docstrings list the new file.
- The hub serves the icon from disk, so it works offline. All pages request `/favicon.ico` on their own, so doc, hub and archive pages are covered.

Tests:
- `tests/test_favicon_endpoint.py` (2 tests): 200, `image/svg+xml`, SVG body; no `no-store` in sensitive mode.
- `tests/ui/test_favicon.py` (3 tests): doc page and hub home load with no response >= 400 and no console error; `fetch('/favicon.ico')` from the page origin returns 200 `image/*`.
- Without the route the 3 UI tests and the first backend test fail (checked).
- Full backend run: 310 passed, 1 skipped. UI file `test_favicon.py`: 3 passed.

Evidence: `tasks/done/serve-a-favicon/curl-favicon.txt` (HTTP 200, `image/svg+xml`), `screenshots/served-icon.png`, `screenshots/doc-page-no-failed-responses.png` (Chrome, throwaway hub on port 8637, zero failed responses).

Known limitation: the icon is SVG served at the `.ico` path. Current Chrome, Firefox and Safari accept it by content type. Very old browsers may not.

### Rework 1
- UI test: the fixed 500 ms wait is replaced by `load` plus a double `requestAnimationFrame` wait (the page polls, so `networkidle` never settles). Ran 3 times, see below.
- `app.py`: the over-long docstring line is rewrapped (100 characters or less).
- Tests: a doc titled `favicon.ico` gets slug `favicon-ico`, a doc titled `favicon` gets slug `favicon`, and `/favicon.ico` still serves the icon. The no-store test now also asserts status 200.
- Cache header: `GET /favicon.ico` sends `Cache-Control: public, max-age=<N>`. N is `favicon.max_age_seconds` in `config.yaml` (default 86400), env `INTERACTIVE_DOCS_FAVICON_MAX_AGE_SECONDS`. `agents/architecture.md` lists the section. Two tests cover the default and the env override.
- Follow-up task: `tasks/todo/declare-favicon-link-in-pages.md`, row added to `tasks/prioritized.csv`.

## Review
Round 1: feature reviewer APPROVED; code reviewer round 2 APPROVED; UI reviewer APPROVED (375, 1440). Reports in `tasks/done/serve-a-favicon/reviews/`; evidence (`curl-favicon.txt`, screenshots) in `tasks/done/serve-a-favicon/`.
- No template change, so no template version bump. Follow-up: `tasks/todo/declare-favicon-link-in-pages.md` (queued in `tasks/prioritized.csv`).
