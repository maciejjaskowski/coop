---
ui_principle: View Utilization
adr: [0051]
findings: []
severity: low
---

# Contain a long tag in the contents panel chip

## Problem
The tag chip that `tocEntryMetaHtml()` renders in the contents panel keeps `whitespace-nowrap`. A 200-character tag is clipped by the panel at 1440 px. Found by the review of `contain-long-tag-in-section-header`, which fixed only the section header chip.

## Acceptance criteria
- [ ] A 200-character tag is fully visible (wrapped or truncated with the full text in a tooltip) in the contents panel at 1440 px.
- [ ] The chip does not widen the contents panel.

## Test plan
- UI test: seed a 200-character tag; the contents panel chip right edge is inside the panel at 1440 px.

## Implementation
- `_template/doc.html` v82: the tag chip from `tocEntryMetaHtml()` drops `whitespace-nowrap` and gets `max-w-full break-all`, so a long tag wraps inside the contents panel. The chip carries `data-toc-tag-chip`. The tag text stays escaped with `escapeHtml`.
- `tests/ui/test_0051_long_tag_containment.py`: two new tests seed a 200-character tag at 1440 px. One checks the chip edges are inside `#toc-panel` and the full text shows. One checks `#toc`, `#toc-panel` and the page do not overflow. Both fail without the change.
- The contents panel is hidden below 1280 px (`xl`), so 375 and 768 px screenshots show no panel.
- Screenshots: `tasks/review/contain-long-tag-in-contents-panel-chip/screenshots/{375,768,1440}.png`.
- `agents/ui-inventory.md` section 4.5: note on the chip wrap.

## Review
Round 1: feature APPROVED, code APPROVED, UI APPROVED. Reports in `tasks/done/contain-long-tag-in-contents-panel-chip/reviews/`, screenshots in `screenshots/`.
Honest notes: `max-w-full` on the chip is redundant and untested.
