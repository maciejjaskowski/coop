---
ui_principle: Touch target
adr: []
findings: []
severity: low
priority: P3
---

# Raise the touch target of #toc-select

## Problem
The `#toc-select` jump menu is about 28 px high at 768 px and below. The phone minimum is 44 px.

## Evidence
UI review 1 of show-sensitive-note-in-sticky-thread-bar, `tasks/done/show-sensitive-note-in-sticky-thread-bar/reviews/review-ui-1.md`, finding 1 (pre-existing).

## Acceptance criteria
- [ ] `#toc-select` is at least `--touch-target-phone` (44 px) high below 768 px.
- [ ] The sticky `#thread-bar` keeps its height and the sensitive note stays visible.
- [ ] The template version and the changelog are bumped.

## Test plan
- UI test at 375 and 768 px: bounding box of `#toc-select` is at least 44 px high.

## Notes
- Non-blocking follow-up from the batch 19 reviews.
