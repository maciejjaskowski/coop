---
ui_principle: Touch target
adr: []
findings: []
severity: medium
priority: P3
---

# Raise the touch targets of the doc and list controls below 768 px

## Problem
At 768 px and below these controls are smaller than 44 px by 44 px: Archive, +Add thread, +tag, edit, the checkbox and the contents select (toc select).

## Evidence
UI reviews of the batch 19 tasks. Related: `raise-toc-select-touch-target`, `raise-touch-targets-in-landing-page-list-controls`, `align-touch-targets-with-768-rule`.

## Acceptance criteria
- [ ] Each listed control is at least 44 px high and wide at 768 px and below.
- [ ] From 768 px up the controls keep their current size.
- [ ] The template version and the changelog are bumped.

## Test plan
- UI test at 375 and 768 px: bounding boxes of each control are at least 44 by 44 px. Check the existing todo tasks first, they may cover part of the list.

## Notes
- Non-blocking follow-up from the batch 20 merge reviews.
