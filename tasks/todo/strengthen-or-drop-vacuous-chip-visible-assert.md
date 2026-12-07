---
ui_principle: Testing
adr: [adr/0054-full-i18n-message-catalog.md]
findings: []
severity: low
priority: P3
---

# Strengthen or drop the vacuous chip visible assert

## Problem
`test_chip_screenshots_adr_0054` has an `is_visible` assert that cannot fail in practice. It gives false confidence.

## Evidence
- Review of test-tidy-2, task add-missing-chip-label-tests-and-assert-chip-screenshots.

## Acceptance criteria
- [ ] The vacuous `is_visible` assert is removed, or replaced with an assert on the chip text.

## Test plan
- Run the affected UI test alone.
