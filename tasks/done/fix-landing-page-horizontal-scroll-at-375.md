---
ui_principle: View Utilization
adr: []
findings: []
severity: medium
---

# Fix horizontal scroll of the landing page at 375 px

## Problem
At 375 px the doc list (landing page) is 442 px wide, so the page scrolls sideways. The header row (title, "Sensitive information" badge, links) is crowded. Seen by the UI reviewers of `declare-favicon-link-in-pages` and `encode-slug-in-doc-list-frame-src-and-prompt`. It is pre-existing, not caused by those commits.

## Acceptance criteria
- [ ] At 375 px `scrollWidth` equals `clientWidth` on the landing page.
- [ ] Layouts at 768 and above do not change, or the change is justified.

## Test plan
- UI test: at 375x800, landing page `scrollWidth` <= viewport width.
- Screenshots at 1440, 1280, 768, 375.

## Implementation
- `index.html`: `#left-pane` is now `w-full max-w-96 min-w-0 shrink` (was `w-96 shrink-0`), `#right-pane` gets `min-w-0 overflow-hidden`, and the header row gets `flex-wrap gap-2` so title, badge and links wrap on a phone. At 768 and wider the left pane stays 384 px.
- `tests/ui/test_landing_page_phone_width.py`: at 375x800 `scrollWidth` <= `clientWidth` (was 442 before); at 768 and 1440 the left pane stays 384 px.
- `agents/ui-inventory.md` section 1.1 Responsiveness updated.
- Screenshots (375, 768, 1280, 1440): `tasks/review/fix-landing-page-horizontal-scroll-at-375/screenshots/`.
- Tests: new UI file 3 passed; `test_0051_slug_in_doc_list_frame_src`, `test_wide_screen_utilization`, `test_0054_language_switcher`, `test_0051_titles_in_doc_list_and_archive` pass; backend 370 passed.

### Rework 1 (UI review: doc could not be opened at 375 px)
- `index.html`: `PHONE_LAYOUT` media query (`max-width: 767px`). `selectDoc` with a slug collapses the left pane on a phone (not persisted), so the doc view gets the full width. The collapse toggle is `max-md:w-11` (44 px) and returns to the list. At 768 and wider nothing changes.
- `tests/ui/test_landing_page_phone_width.py`: added tests for an 80-character unbreakable title (no page scroll), for a non-zero doc frame width after opening a thread at 375, and for reopening the list with a 44 px toggle. The open-doc and reopen-list tests failed before the change.
- `agents/ui-inventory.md` section 1.1 updated and re-wrapped.
- Screenshots `landing-*` and `opened-*` at 375, 768 and 1440 refreshed.
- Tests: new file 6 passed, `test_wide_screen_utilization` 19 passed, `test_0054_language_switcher` 14 passed.

## Review
Round 1: feature reviewer, code reviewer and UI reviewer returned CHANGES REQUESTED (a doc could not be opened at 375 px). The implementer reworked it (`PHONE_LAYOUT` collapse of the left pane, 44 px toggle).
Round 2: feature, code and UI reviewers all APPROVED. Reports in `tasks/done/fix-landing-page-horizontal-scroll-at-375/reviews/`; screenshots in `tasks/done/fix-landing-page-horizontal-scroll-at-375/screenshots/` and `screenshots-ui/` (reviewer).
- Template version: not touched by this task (upgrade is at v87).
Non-blocking follow-ups:
- The 767 px phone breakpoint is duplicated between JS (`PHONE_LAYOUT`) and Tailwind `max-md`. Follow-up: `align-phone-breakpoint-js-with-tailwind-max-md`.
- A long-title card can overflow and overlap the scope of the existing `fix-long-title-overflow` task.
- The links in the doc list are below 44 px touch targets.
- Colour contrast of some landing page text.
- Behaviour at exactly 768 px is not specifically tested.
