---
ui_principle: Reliability
adr: []
findings: []
severity: medium
---

# Make the API fetches prefix aware

## Problem
The `/api/...` fetches in `index.html`, `archive.html` and `_template/doc.html` are absolute. Behind a path prefix they return 404 and the pages show console errors. Only the tab icon is prefix aware (task `prefix-aware-favicon-href`).

## Evidence
Feature review 1 of prefix-aware-favicon-href, finding 2: `tasks/done/prefix-aware-favicon-href/reviews/review-feature-1.md`.

## Acceptance criteria
- [ ] Every `fetch` of an `/api/...` route uses the path prefix, as the favicon href does.
- [ ] Behind `/hubprefix` the three pages load a doc, a list and the archive without a 404.
- [ ] Without a prefix nothing changes.
- [ ] The template version and the changelog are bumped.

## Test plan
- UI test: serve the hub under a Starlette `Mount` (as `test_favicon_href_follows_path_prefix` does) and assert no failed `/api/` request on the three pages. Open question: the limit for prefixes named like a page file (see `document-favicon-prefix-limit-for-archive-named-segments`).

## Notes
- Non-blocking follow-up from the batch 20 merge reviews.

## Implementation
- `index.html`, `archive.html`, `_template/doc.html` (template v107, v103 at implementation): the head script now defines a global `PATH_PREFIX` (the pathname minus the page file, as the favicon href already did). Every `fetch` of an `/api/...` route is `PATH_PREFIX + "/api/..."` or `${PATH_PREFIX}/api/...`.
- Also made prefix aware, because the pages break behind a prefix without it: the shared `/_template/...` script tags (now written by `document.write` in order), thread links, the doc iframe `src`, and the static nav links (`data-route`: `/api/instructions`, `/archive`, `/`).
- Tests: `tests/ui/test_favicon.py` adds `test_make_api_fetches_prefix_aware_pages_load_without_failed_requests` (3 pages behind `/hubprefix`: no 4xx/5xx response, no console error, `escapeHtml` loaded) and `test_make_api_fetches_prefix_aware_hub_lists_and_archive_lists_docs_behind_prefix`. They fail on the old pages (4 failed) and pass now. `tests/test_0051_shared_escape_html.py` expects the new script tag form.
- Docs: `agents/ui-inventory.md`, `agents/architecture.md`. `coop-api.md` is not in this repo. No ADR.
- Run: `pytest -q -p no:tach --ignore=tests/ui` (445 pass), `-q scripts` (116 pass), `tests/ui/test_favicon.py` (13 pass).
- Merge: the template version was renumbered from 103 to 107, and the five `/api/` fetches that other tasks added (listener clear, hand-over, onboarding, agent instructions) now use `PATH_PREFIX`.
- Open questions: prefixes whose last segment is `archive`, `index.html` or `doc.html` are still mis-stripped (task `document-favicon-prefix-limit-for-archive-named-segments`).
- Limitations: no screenshots (no visual change). The hub-side routes that print absolute URLs (for example the protocol text) are not changed.

## Review
- Rounds: 1 (feature 1, UI 1, code 1). Final verdicts: feature APPROVED, UI APPROVED, code APPROVED, all on 862e387 (merge a2b43c2). No CHANGES REQUESTED round.
- Feature findings (should): a protocol-relative prefix (`//host/...`) makes `PATH_PREFIX` a foreign origin; no UI test with a hostile prefix. Nits: `document.write` is deprecated; POST paths are not exercised behind a prefix.
- Code findings: the head script is duplicated in three files (should, accepted as debt); `FAILED_API_REQUEST_FLOOR` duplicates `ERROR_STATUS_FLOOR`; the test waits only two animation frames (nits).
- UI finding (nit): a fresh doc logs `404 /api/state` as a console error with or without a prefix (pre-existing).
- Outcome: approved. At merge the template version moved from 103 to 107 (v103 to v106 taken by upgrade), and the `/api/` fetches added by hand-over, stop-agent and edit-instructions were made prefix aware in the same merge commit.
- Accepted limits, filed as follow-ups: collapse leading slashes in `PATH_PREFIX` and add a hostile prefix test; `document.write` deprecation; POST paths not tested behind a prefix; duplicated floor constant; two-frame wait.
- Reports in `tasks/done/make-api-fetches-prefix-aware/reviews/`, screenshots in `tasks/done/make-api-fetches-prefix-aware/`.
