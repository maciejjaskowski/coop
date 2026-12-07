---
ui_principle: View Utilization
adr: [adr/0051-sanitize-rendered-markdown.md]
findings: []
severity: medium
---

# Fix long title overflow on the doc page and clipping in the doc list

## Problem
Follow-up from the UI review of `escape-doc-title-in-page-head`. The doc page `<h1>` has no `break-words`: at 375 px a long title makes the page 860 px wide (a `</title><script>` title 387 px). The doc list at `/` clips long titles and slugs.

## Acceptance criteria
- [x] The `<h1>` wraps long unbroken titles (`break-words`); the page is not wider than the viewport at 375 px.
- [x] The doc list truncates title and slug with an ellipsis and puts the full text in a `title` attribute.
- [x] No horizontal page scroll at 375 px for any title length.
- [x] At 1280 and 1440 px (header row is `xl:flex-nowrap`), an unbroken title of about 120 characters does not make the page scroll sideways and does not push the language switcher and the search box off screen. Fix idea: `min-w-0 break-words` on the `<h1>`. Note: two backend tests assert the exact string `<h1 class="text-xl font-bold">`, so change them together with the class list (UI review of `i18n-language-switcher`; same `<h1>` as the first criterion, so no separate task).
- [x] The doc list at `/` has no horizontal page scroll at 375 px even with short titles: the existing two-pane layout (sidebar plus right pane "Select a thread") makes `documentElement.scrollWidth` exceed the viewport (UI review of `escape-titles-in-doc-list-and-archive`).

## Test plan
- UI suite at 375 px: create a doc with a very long title; assert `document.documentElement.scrollWidth <= innerWidth` on the doc page and on `/`; assert the `title` attribute holds the full title. Repeat at 1280 and 1440 px with an unbroken ~120 character title: no sideways scroll, and the language switcher and search box are inside the viewport.

## Implementation
- `_template/doc.html` (template v88): `<h1>` class list is now `min-w-0 break-words text-xl font-bold`. The two backend tests that assert the exact `<h1>` string were updated.
- `index.html`: each doc list card shows title and slug on separate `truncate` lines (`data-thread-title`, `data-thread-slug`) with the full text in `title`. `#left-pane` has `max-w-[calc(100%-1rem)]` (viewport minus the toggle); `#right-pane` has `min-w-0 overflow-hidden`. Together they remove the 375 px sideways scroll on `/`.
- `agents/ui-inventory.md` updated.
- Tests: `tests/ui/test_0051_long_title_containment.py` (8 tests, 120/80-char unbroken titles, 375/1280/1440 px; no sideways scroll on doc page and `/`, switcher and search box inside the viewport, ellipsis and `title` attributes). 6 of them failed before the fix. Related UI files and the backend suite (370) pass.
- Screenshots: `tasks/review/fix-long-title-overflow-and-doc-list-clipping/screenshots/` at 375, 768, 1440 px.
- Limits: at 375 px the right pane is 0 px wide, so the "Select a thread" hint is clipped there; the sibling task `fix-landing-page-horizontal-scroll-at-375` changes the phone layout of `index.html`, so a merge conflict in `index.html` is likely.

## Review
Round 1: feature, code and UI reviewers all APPROVED. Reports in `tasks/done/fix-long-title-overflow-and-doc-list-clipping/reviews/`; screenshots in `screenshots/` (implementer) and `screenshots-ui/` (reviewer).
Merge: `upgrade` was merged into the branch with conflicts in `index.html` (`#left-pane`, `#right-pane`) and `_template/doc.html` (changelog). Resolution: kept the landing-page phone layout (`PHONE_LAYOUT`, `max-md` toggle) and its `#left-pane` classes (`w-full max-w-96 min-w-0 shrink`, header `flex-wrap gap-2`); kept this task's `min-w-0 overflow-hidden` on `#right-pane` and the `docCardHtml` truncated title and slug lines. Both `tests/ui/test_0051_long_title_containment.py` (8 passed) and `tests/ui/test_landing_page_phone_width.py` (6 passed) pass after the merge; no test was changed.
- Template version: v89 (upgrade was at v88; changelog order kept, oldest first).
Non-blocking follow-ups:
- At 375 px the right pane is 0 px wide on `/` (measured again after the merge: right pane 0 px, left pane 331 px plus the 44 px toggle). It still holds; it is owned by the landing page phone layout, where the right pane shows only the empty state until a thread opens.
- Touch targets below 44 px at 768 and below: Archive, + Add thread, + Add group, pane toggle, card link. Follow-up: `raise-touch-targets-in-landing-page-list-controls`.
- The `<h1>` class string is duplicated in `tests/test_escape_doc_title.py` and `tests/test_harden_doc_page_placeholder_substitution.py`. Follow-up: `share-h1-class-constant-in-title-tests`.
- Possible timing race in the title containment tests: they should wait for `#language-switcher`. Follow-up: `wait-for-language-switcher-in-title-containment-tests`.
- At 768 px the heading and the badge are crowded.
- A 1280 px flake did not reproduce in 5 runs.
