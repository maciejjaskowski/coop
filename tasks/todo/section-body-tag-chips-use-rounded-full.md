---
ui_principle: Consistency
adr: [adr/0054-full-i18n-message-catalog.md]
findings: []
severity: low
priority: P3
---

# Section body tag chips use rounded-full

## Problem
The tag chips in the section header in the document body use `rounded-full`. When they wrap to two lines they look like ovals. The contents panel chips got `.toc-chip` for this (task `soften-wrapped-chip-radius-in-contents-panel`).

## Evidence
Feature review 1 of soften-wrapped-chip-radius-in-contents-panel, note 1: `tasks/done/soften-wrapped-chip-radius-in-contents-panel/reviews/review-feature-1.md`.

## Acceptance criteria
- [ ] A wrapped tag chip in the section body is a rounded rectangle; a one-line chip is still a pill.
- [ ] The rule is the same as `.toc-chip` (radius is half of the chip line height).
- [ ] The template version and the changelog are bumped.

## Test plan
- UI test: computed radius of a wrapped body tag chip is at most half a line height; a short chip radius is at least half its height (as in `tests/ui/test_0054_wrapped_chip_radius_in_contents_panel.py`).

## Notes
- Non-blocking follow-up from the batch 20 merge reviews.
