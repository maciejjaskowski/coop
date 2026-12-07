---
ui_principle: Safe rendering
adr: [adr/0051-sanitize-rendered-markdown.md]
findings: []
severity: high
---

# Escape doc titles in the doc list and the archive

## Problem
Follow-up from the UI review of `escape-doc-title-in-page-head`. `index.html` (line ~83) and `archive.html` (line ~36) render `${d.title}` unescaped. The doc list at `/` runs `<img onerror>` titles and injects real `<img>` and `<svg onload>` elements. This is a stored XSS: anyone who can create a doc can run script for every visitor of `/`.

## Acceptance criteria
- [ ] Titles are escaped (or set with `textContent`) in `index.html` and `archive.html`, and in every other page that lists titles.
- [ ] A title `<img src=x onerror=...>` or `<svg onload=...>` shows as text and sets no window flag.
- [ ] Normal titles (with `&` and quotes) render as before.

## Test plan
- UI suite: create docs with hostile titles, open `/` and the archive, assert no window flag and no injected `img`/`svg` elements; assert the visible text equals the title.

## Implementation

### Changes
- `index.html`, `archive.html`: added a local `escapeHtml()` (table-driven, no magic constants). Escaped title, slug, group, agent id in text and attribute positions; slug in links goes through `encodeURIComponent`. Counts are numbers and need no escaping.
- No other page lists titles (`_template/doc.html` title is escaped server-side since task `escape-doc-title-in-page-head`).
- Docs: `agents/ui-inventory.md` (sections 1 and 2) and an amendment bullet in ADR 0051 (stays Accepted, no decision changed). `coop-api.md`, `architecture.md`, `CONTEXT.md`, `prd.md` need no change (no API, term or behaviour change). No template version bump (only `_template/doc.html` is versioned).
- Removed the task from `tasks/prioritized.csv`.

### Tests
- New `tests/ui/test_0051_titles_in_doc_list_and_archive.py` (2 tests, marker `ui`): hostile titles `<img src=x onerror=...>`, `<svg onload=...>`, `</title><script>...`, plus a title with `&`, quotes and `<b>`; open `/` and `/archive`; assert no window flag, no injected `img`/`svg`/`script`/`b`/`[onerror]` elements, and that the visible text equals each title.
- Backend: 299 passed, 1 skipped (`-p no:tach`).
- Manual: throwaway hub on port 8191 with temp data dir, screenshots in `tasks/review/escape-titles-in-doc-list-and-archive/screenshots/` (`doc-list.png`, `archive.png`) show hostile titles as literal text.

### Fail-without-fix proof
Swapped the HEAD versions of `index.html` and `archive.html` in place: both tests failed with `AssertionError: __pwn_title_img`. Restored the fix: both pass.

### Open questions
- None.

### Known limitations
- `escapeHtml()` is duplicated in both pages (they are standalone pages with no shared script). A shared static script could replace it later.
- Section tab titles/ids in `onclick` strings in `doc.html` remain open (separate task `escape-section-tab-title-and-ids`).
- Group names are slugified by the server, so a hostile group cannot be created through the API; escaping is defense in depth, not covered by a test.

## Review
Round 1, three reviewers: feature APPROVED, code APPROVED, UI APPROVED. Reports in `tasks/done/escape-titles-in-doc-list-and-archive/reviews/`; screenshots (implementer's `doc-list.png`, `archive.png`; reviewer's `r1-*` at 375 and 1440 px) in `tasks/done/escape-titles-in-doc-list-and-archive/`.
- Non-blocking notes, now follow-ups: `escapeHtml` is duplicated in `doc.html`, `index.html`, `archive.html` (`share-escape-html-between-pages`); `index.html` `frame.src` (~168) and `prompt()` (~296) lack `encodeURIComponent`, not exploitable (`encode-slug-in-doc-list-frame-src-and-prompt`); group and agent id escaping has no test (`test-escaping-of-group-and-agent-id-in-doc-list`).
- UI note: at 375 px `/` overflows horizontally because of the existing two-pane layout (sidebar plus right pane), same at 1440, not touched by this diff; added to `fix-long-title-overflow-and-doc-list-clipping`.
- Merged into `upgrade` with `--no-ff`. Backend after merge: 299 passed, 1 skipped.
