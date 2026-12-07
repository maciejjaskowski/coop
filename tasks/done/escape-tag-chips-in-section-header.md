---
ui_principle: No surprises
adr: [0051]
findings: []
severity: high
---

# Escape tag chips in the section header

## Problem
`tagChips` and `tagChipsOrPending` in `_template/doc.html` (~line 2036) put `${t}` into the section header tag chip without `escapeHtml`. Tags are user input through `/api/tags`. A tag such as `<img src=x onerror=...>` runs script when the section header renders. The TOC chip already escapes.

## Evidence
- The UI reviewer of `escape-section-tab-title-and-ids` reproduced script execution with a hostile tag (`window.__chip === 1`). Screenshot: `tasks/done/escape-section-tab-title-and-ids/screenshots/r1-1440-12-hostile-tag-chip.png`.

## Acceptance criteria
- [ ] Tags are escaped in every chip renderer (`rg` for other tag renderings in `_template/doc.html`, `index.html`, `archive.html` and the doc list).
- [ ] A UI test with a hostile tag fails without the fix and passes with it.
- [ ] The template version is bumped (header and changelog).

## Notes
- Live XSS: first row in `tasks/prioritized.csv`.
- Listed in ADR 0051 under 'Not sanitized and still open'.

## Implementation
- `tagChips` in `_template/doc.html` now puts each tag through `escapeHtml`. `tagChipsOrPending` calls `tagChips`, so the pending echo is covered too. No other place renders a free-text tag as HTML: the ToC chip already escaped, the tag editor value is escaped, `index.html` shows only fixed labels with counts, and `archive.html` has no tag rendering.
- Template version 63 (header and changelog line).
- UI test `tests/ui/test_0051_hostile_tags.py`: a hostile `<img onerror>` tag, a `" onfocus=` attribute breakout tag, and a pending tag saved through the editor. Without the fix both tests fail (`window.__pwn_chip_img` is 1); with the fix they pass.
- ADR 0051 'still open' bullet removed; `agents/ui-inventory.md` updated.
- Screenshots: `tasks/review/escape-tag-chips-in-section-header/screenshots/hostile-tag-chip-375.png` and `hostile-tag-chip-1440.png`.

### Rework 1
- The ui-inventory bullet moved to section 9 Tags.
- Each header tag chip now has a static `data-tag-chip` attribute (mentioned in the version 63 changelog). The test selects on it, not on Tailwind classes or "Seen by" text.
- `assert_nothing_executed` waits for two animation frames (the page polls, so networkidle never settles), not a fixed delay. The tag editor input locator is one constant.
- Follow-up tasks filed: `contain-long-tag-in-section-header`, `raise-tag-button-touch-target`, `fit-tag-editor-popover-at-375`.
