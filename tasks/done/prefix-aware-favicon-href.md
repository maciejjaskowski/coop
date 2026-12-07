---
ui_principle: Consistency
adr: []
findings: []
severity: low
---

# Make the favicon href work behind a path prefix

## Problem
The head icon link uses the absolute href `/favicon.ico`. A hub served behind a path prefix requests the wrong URL. A relative href cannot work for both `/` and `/<slug>/doc.html`. The limit is documented in the template v77 changelog.

## Acceptance criteria
- [x] Behind a path prefix the icon request reaches the hub favicon route.
- [x] Without a prefix nothing changes.

## Test plan
- UI test: serve the pages behind a prefix (or inject the prefix) and check the icon href answers 200.

## Implementation
- A head script in `index.html`, `archive.html` and `_template/doc.html` (template v95) strips the page file from `location.pathname` and sets the icon href to `<path prefix>/favicon.ico`. Without a prefix the href stays `/favicon.ico`.
- UI test `test_favicon_href_follows_path_prefix` (3 pages) serves the hub under `/hubprefix` through a Starlette `Mount` and checks the icon href resolves to the prefixed route and answers 200. `Hub.start()` in `tests/ui/conftest.py` accepts the served app.
- `agents/ui-inventory.md` and `agents/architecture.md` updated. No ADR applies. Not changed: the other `/api/...` fetches stay absolute.

## Review
Round 1: feature PASS, code PASS, UI PASS (all non-blocking). No round 2. Reports in `tasks/done/prefix-aware-favicon-href/reviews/`; the UI reviewer's screenshots (hub, archive, doc at 375, 768, 1440) in `screenshots-ui/`.
Merge: `upgrade` was merged into the branch. Conflict in `_template/doc.html` (header and history comment): the task's v92 was renumbered to v95 (upgrade was at v94); upgrade's v92 to v94 history entries kept, the task's entry added as v95. `agents/ui-inventory.md` favicon mention changed from v92 to v95. The template header reads v95.
Non-blocking follow-ups:
- A prefix whose last segment is `archive`, `index.html` or `doc.html` is mis-stripped (hub root at `/team/archive/` gives `/team/favicon.ico`): `document-favicon-prefix-limit-for-archive-named-segments`.
- The other `/api/...` fetches stay absolute and 404 behind a prefix: `make-api-fetches-prefix-aware`.
- The head script is copied in three files (index.html, archive.html, _template/doc.html); a regex fix needs three edits. A test covers all three.
