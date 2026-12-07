---
ui_principle: Touch target
adr: []
findings: []
severity: medium
priority: P3
---

# Raise touch targets in the landing page list controls

## Problem
At 768 px and below, the Archive link, + Add thread, + Add group, the pane toggle and the thread card link in the landing page list are smaller than 44 px.

## Evidence
- UI review of fix-long-title-overflow-and-doc-list-clipping and fix-landing-page-horizontal-scroll-at-375 (non-blocking; owner decision pending for the 768 px point).

## Acceptance criteria
- [ ] Each of the five controls is at least 44 px high and wide at 768 px and below.
- [ ] Layouts above 768 px do not change.

## Test plan
- UI test measures each control at 768 and 375 px.
