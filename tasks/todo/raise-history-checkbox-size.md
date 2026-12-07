---
ui_principle: Touch target
adr: [adr/0054-full-i18n-message-catalog.md]
findings: []
severity: low
priority: P3
---

# Enlarge the history checkboxes

## Problem
The checkboxes in the history panel are 13x13 px, below the 24 px minimum target (44 px below 768 px). Found in the UI review of task i18n-move-dynamic-strings.

## Acceptance criteria
- [ ] Each history checkbox (or its label) has a target of at least 24x24 px, and 44x44 px at 768 px and below.

## Test plan
- UI: measure the target size at 1440 and 375 px.
