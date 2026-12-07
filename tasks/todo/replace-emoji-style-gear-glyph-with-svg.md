---
ui_principle: Consistency
adr: []
findings: []
severity: low
priority: P3
---

# Replace the emoji-style gear glyph with an SVG

## Problem
The gear button in `index.html` uses a text glyph. On macOS it shows as an emoji-style picture, and it looks different on other systems.

## Evidence
- UI review of index-phone-and-i18n-polish, nit.

## Acceptance criteria
- [ ] The gear is an inline SVG that uses `currentColor`.
- [ ] The accessible name stays `index.settings_title`; contrast is at least 4.5:1.
- [ ] Screenshot at 1440, 768 and 375 px.

## Test plan
- Run the affected test file alone; backend `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`.
