---
ui_principle: At first glance
adr: []
findings: []
severity: low
---

# Declare the favicon with a link tag in every page head

## Problem
`serve-a-favicon` serves the icon at `/favicon.ico`, and browsers find it by convention. No page declares it. Safari and some tools need an explicit link. The icon is SVG at an `.ico` path, so the type must be stated. A hub behind a path prefix would request the wrong URL.

## Acceptance criteria
- [ ] The heads of `index.html`, `archive.html` and `_template/doc.html` contain `<link rel="icon" type="image/svg+xml" href="/favicon.ico">`.
- [ ] The tab icon shows in Chrome, Firefox and Safari (Safari fallback checked).
- [ ] The link works behind a path prefix (relative or prefix-aware href), or the limit is documented.
- [ ] The template version is bumped (max+1) with a changelog entry.

## Test plan
- UI suite: each page has the link tag in its head, and the href resolves to 200.
- `tests/test_template_version_tagging.py` stays green.

## Notes
- Follow-up of `serve-a-favicon` (low severity, review finding).

## Implementation
- `index.html`, `archive.html` and `_template/doc.html` declare `<link rel="icon" type="image/svg+xml" href="/favicon.ico">` right after the charset meta.
- Template version bumped 73 to 74 with a changelog entry (v74) in the header comment of `_template/doc.html`.
- Path prefix limit: the href is absolute, so a hub served behind a path prefix would request the wrong URL. The hub itself serves from the root, so this is documented in the v74 changelog entry and not fixed. A doc page lives at `/<slug>/doc.html`, so a relative href would need a different value per page.
- Tests (`tests/ui/test_favicon.py`, written first): each of the hub home, archive and a doc page has exactly one head icon link with the SVG type and the `/favicon.ico` href, and the resolved href answers 200. No ADR, so no ADR-numbered names; they extend the existing favicon test file.
- Results: UI `test_favicon.py` 6 passed; backend suite 349 passed, 1 skipped (includes `test_template_version_tagging.py`).
- Screenshots: none. A headless browser has no visible tab icon, so before/after has no visible difference. Chrome, Firefox and Safari tab checks stay manual.

## Review
Round 1 (commit 5427fa4): feature APPROVED, code APPROVED, UI APPROVED. Code notes (low, optional): (1) `agents/ui-inventory.md` had no line for the head icon link - fixed in the merge; (2) the Safari/Firefox/Chrome tab check is manual - filed as a follow-up. Reports in `tasks/done/declare-favicon-link-in-pages/reviews/`.
Evidence: `tests/ui/test_favicon.py` 6 passed (3 new); mutation (link removed from archive.html, broken href in doc.html) failed 3 tests; backend suite 349 passed; screenshots at 1440/1280/768/375 for landing, doc, archive, 404 in `tasks/done/declare-favicon-link-in-pages/screenshots/`.
Merge: template renumbered 74 -> 77 (upgrade was at v76), changelog kept oldest first; one line about the head icon link added to `agents/ui-inventory.md`.
Follow-ups: `fix-landing-page-horizontal-scroll-at-375` (pre-existing, landing page 442 px wide at 375), `record-manual-browser-tab-favicon-check`, `prefix-aware-favicon-href`.
