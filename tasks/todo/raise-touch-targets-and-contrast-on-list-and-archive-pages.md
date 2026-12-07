---
ui_principle: Touch target
adr: []
findings: []
severity: medium
priority: P3
---

# Raise touch targets and contrast on the list and archive pages

## Problem
On the list and archive pages the text controls (protocol link, + Add group, + Add thread, Archive, Archived threads, Unarchive, Back) are 16 px high, and slate-400 secondary text has 2.45 to 2.56:1 contrast. Related open tasks: raise-touch-targets-in-landing-page-list-controls and raise-touch-targets-in-doc-and-list-controls-below-768; check them first and merge this one into them if they already cover the archive page. Found in UI review 1 of i18n-server-rendered-strings (pre-existing).

## Acceptance criteria
- [ ] Controls on the archive page are at least 44 px high at 768 px and below, and at least 24 px above.
- [ ] Secondary text on both pages has at least 4.5:1 contrast.

## Test plan
- UI test measures sizes and computed contrast on both pages in en and pl.
