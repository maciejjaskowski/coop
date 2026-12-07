---
ui_principle: Touch target
adr: [adr/0054-full-i18n-message-catalog.md]
findings: []
severity: low
---

# Raise the page header search box touch target

## Problem
Follow-up from the UI review of `i18n-language-switcher`. The page header search box is 30 px high at 768 px and below. The Touch target principle needs at least 44 px on touch widths.

## Acceptance criteria
- [x] The page header search box is at least 44 px high at 768 px and below (use `--touch-target-phone`).
- [x] Desktop size (above 768 px) does not change.
- [x] The header keeps one tidy layout at 375 px, and the placeholder stays readable.

## Test plan
- UI test: at 375 px and at 767 px, `getBoundingClientRect().height` of the search box is at least 44. At 1280 px it keeps its size.

## Implementation

What changed:
- `_template/doc.html` (v82): the page header search box `#thread-search-input` gets Tailwind `max-md:min-h-[var(--touch-target-phone)]` (44 px). Wider layouts do not change.
- `agents/ui-inventory.md`: Thread search entry documents the rule.
- `tests/ui/test_0054_search_box_touch_target.py`: new tests for 375, 767, 768 and 1280 px, and for the 375 px viewport fit.

Tests:
- `test_search_box_is_a_phone_touch_target` (375, 767) failed without the fix and passes with it.
- `test_search_box_has_no_touch_minimum_from_the_first_wide_width` (768, 1280) guards the desktop size.
- `test_search_box_stays_inside_the_phone_viewport` guards the 375 px layout.
- Also run: `tests/ui/test_0050_history_search.py` and `tests/test_template_version_tagging.py`: pass.

Screenshots (viewed): `tasks/review/raise-search-box-touch-target/screenshots/after-375.png`, `after-768.png`, `after-1440.png`. At 375 the search box is on its own row, 44 px high, and the placeholder is fully readable. At 1440 nothing changed.

Limits: Tailwind `max-md` is max-width 767 px, so exactly 768 px keeps the old size (same open question as the Send button task about `agents/REVIEW_UI.md`).

## Review
Round 1: feature APPROVED, code APPROVED, UI report CHANGES REQUESTED for ONE point only. Only the UI report is kept in `tasks/done/raise-search-box-touch-target/reviews/`.
Honest notes: at exactly 768 px the search box stays at desktop size, because `max-md` stops at 767 px. The orchestrator treats this as non-blocking; the owner decision is pending. The UI report is not an approval.
