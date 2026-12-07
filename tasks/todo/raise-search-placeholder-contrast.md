---
ui_principle: Contrast
adr: []
findings: []
severity: low
priority: P3
---

# Raise the contrast of the search box placeholder

## Problem
The placeholder of `#thread-search-input` is gray-400, about 2.6:1 on white. WCAG AA needs 4.5:1 for normal text.

## Evidence
UI review 1 of shorten-search-box-placeholder-at-xl-with-long-title, `tasks/done/shorten-search-box-placeholder-at-xl-with-long-title/reviews/review-ui-1.md`.

## Acceptance criteria
- [ ] The placeholder contrast is at least 4.5:1 at 375, 768, 1280 and 1440 px.
- [ ] The class is `placeholder:text-slate-600`, as in `raise-tag-button-contrast`.
- [ ] The template version and the changelog are bumped.

## Test plan
- UI test: computed placeholder colour against the input background is at least 4.5:1 (use the helper of `tests/ui/test_0051_tag_button_contrast.py`).

## Notes
- Non-blocking follow-up from the batch 19 reviews.
