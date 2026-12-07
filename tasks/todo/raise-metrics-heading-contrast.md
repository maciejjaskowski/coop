---
ui_principle: Contrast
adr: [adr/0054-full-i18n-message-catalog.md]
findings: []
severity: low
priority: P3
---

# Raise the contrast of the Metrics heading

## Problem
The "Metrics" heading in the contents panel has a contrast of 2.56:1 (slate-400 on white). WCAG AA needs 4.5:1 for normal text. Found in the UI review of task i18n-move-dynamic-strings.

## Acceptance criteria
- [ ] The heading text has at least 4.5:1 contrast in en and pl.

## Test plan
- UI: measure the computed contrast of the heading.
