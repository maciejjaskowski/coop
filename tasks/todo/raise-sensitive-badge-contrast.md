---
ui_principle: Contrast
adr: []
findings: []
severity: low
priority: P3
---

# Raise the contrast of the sensitive information badge

## Problem
The sensitive information badge has a contrast of 3.07:1. WCAG AA needs 4.5:1 for normal text.

## Evidence
UI review of the batch 19 tasks (sensitive note in the sticky thread bar; see `tasks/done/show-sensitive-note-in-sticky-thread-bar/reviews/`).

## Acceptance criteria
- [ ] The badge text has a contrast of at least 4.5:1 at 375, 768, 1280 and 1440 px.
- [ ] The template version and the changelog are bumped.

## Test plan
- UI test: computed colour against the background is at least 4.5:1 (helper of `tests/ui/test_0051_tag_button_contrast.py`).

## Notes
- Non-blocking follow-up from the batch 20 merge reviews.
