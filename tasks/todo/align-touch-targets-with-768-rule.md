---
ui_principle: Touch target
adr: []
findings: []
severity: low
priority: P3
---

# Align the touch-target breakpoint with the 768 px rule

## Problem
Touch-target classes use `max-md:` (below 768 px), while the rule says 44 px at 768 px and below. At exactly 768 px the controls keep their desktop size (for example the search box is 30 px high and `#toc-select` about 28 px). Owner decision: non-blocking, "poprawimy kiedy indziej". Do this task last.

## Evidence
UI reviews of batch 19 (`tasks/done/*/reviews/review-ui-1.md`) and the earlier `raise-tag-button-contrast` review.

## Acceptance criteria
- [ ] Every touch-target `max-md:` class is `max-[768px]:`, in the same way everywhere.
- [ ] The touch-target tests check 768 px as well as 375 px.
- [ ] The template version and the changelog are bumped.

## Test plan
- UI tests of the touch-target tasks at 375, 768 and 1440 px; each asserts 44 px at 768 px.

## Notes
- Non-blocking follow-up from the batch 19 reviews.
