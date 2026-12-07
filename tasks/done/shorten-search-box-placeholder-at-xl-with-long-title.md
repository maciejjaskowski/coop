---
ui_principle: No lost content
adr: [adr/0054-full-i18n-message-catalog.md]
findings: []
severity: low
---

# Keep the search box placeholder readable at xl with a long title

## Problem
Follow-up from the UI review of `i18n-language-switcher`. At xl widths with a long title, the header search box shrinks to 128 px and the placeholder "Search this thread (press / )" is cut off.

## Acceptance criteria
- [x] With a long title at 1280 and 1440 px, the search box keeps enough width to show the full placeholder, or the placeholder is shortened (a catalog string) so that it fits.
- [x] The title still wraps or truncates (see `fix-long-title-overflow-and-doc-list-clipping`), not the search box.

## Test plan
- UI test: long title at 1280 px; the search box inner width is at least the text width of its placeholder.

## Implementation
- The search box placeholder is now a catalog string (ADR 0054): `search.placeholder` is "Search (/)" in en and "Szukaj (/)" in pl. The aria-label moved to the catalog too (`search.label`, en "Search this thread", pl "Szukaj w wątku"). `applyStaticChrome()` in `_template/doc.html` sets both (`data-i18n-placeholder`, `data-i18n-aria-label`) at load and on a language change (before the merge of upgrade it was `renderSearchBox()`). Template version 94 (was 89 before the merge).
- The placeholder is short enough for the 128 px box that the header row leaves at xl with a long title. The title still wraps; the box keeps its width.
- Test: `tests/ui/test_0054_search_box_placeholder_fit.py`. The placeholder text width (canvas measure) fits the input inner width at 1280 and 1440 px, in en and pl. The box stays inside the viewport at 375/768/1280/1440 px.
- Screenshots: `tasks/done/shorten-search-box-placeholder-at-xl-with-long-title/screenshots/after-{375,768,1280,1440}.png` (long title). Viewed all; no overflow, placeholder fully visible.
- Touch target (44 px at 768 px and below) and placeholder colour are unchanged.

## Review
Round 1: feature APPROVED, code APPROVED, UI APPROVED (non-blocking findings only). No round 2. Reports in `tasks/done/shorten-search-box-placeholder-at-xl-with-long-title/reviews/`; implementer screenshots in `screenshots/` (after-*), the UI reviewer's set (review-*, focus-*) in `screenshots-ui/`.
Merge: `upgrade` was merged into the branch. Upgrade moved the static strings (including the search box) into the catalog with `data-i18n-*` attributes (template v91). Resolution: upgrade's markup and `applyStaticChrome()` kept, `renderSearchBox()` dropped; the short values "Search (/)" and "Szukaj (/)" set on `search.placeholder` in upgrade's catalogs; the pl `search.label` stays upgrade's "Szukaj w tym wątku". `tests/ui/test_0054_static_chrome_strings.py` constants for the placeholder were updated to the short texts. Template version is v94 (upgrade was at v93). The literal placeholder and aria-label in the static HTML no longer exist after the merge.
Non-blocking follow-ups:
- Catalog and static HTML (placeholder, aria-label, pl aria-label) agreement and en/pl key parity: `test-search-placeholder-static-html-matches-catalog`.
- `LONG_TITLE` uses a bare `* 3`: `name-test-constants-in-sticky-note-and-search-tests`.
- Placeholder grey (about 2.6:1 on white) is below 4.5:1: `raise-search-placeholder-contrast`.
- AC2 (title wraps, box keeps width) has no assertion in this test; it is covered by the earlier long-title task.
- Touch target at exactly 768 px (30 px high): non-blocking by owner decision ("poprawimy kiedy indziej"). The UI report is not an approval for that point: `align-touch-targets-with-768-rule`.
