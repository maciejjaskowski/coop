---
ui_principle: View Utilization
adr: [0051]
findings: []
severity: low
---

# Contain a long tag in the section header

## Problem
A 200-character tag is clipped by the section card: the chip is `whitespace-nowrap` and overflows. Found by the UI review of `escape-tag-chips-in-section-header`; the same on the `upgrade` baseline.

## Acceptance criteria
- [ ] A 200-character tag is fully visible (wrapped or truncated with the full text in a tooltip) at 375 and 1440 px.
- [ ] The chip does not widen the section card.

## Test plan
- UI test: seed a 200-character tag; the chip right edge is inside the section card at 375 and 1440 px.

## Implementation
- `tagChips` in `_template/doc.html`: the header chip lost `whitespace-nowrap` and gained `max-w-full break-all`; `rounded-full` became `rounded-2xl` so a wrapped chip keeps a sane shape. A 200-character tag now wraps inside the section card, stays fully visible (no tooltip needed) and does not widen the card.
- Template version 75 at merge (72 on the branch, renumbered after upgrade reached 74; header and changelog line). `agents/ui-inventory.md` section 9 updated.
- UI test `tests/ui/test_0051_long_tag_containment.py` (375 and 1440 px): chip text is the full tag, chip edges are inside the card, chip has no horizontal overflow, card edges are the same with a short and a long tag. The visibility tests failed before the fix (chip right edge 1694 px against card edge 1424 px at 1440 px) and pass after.
- Also run: `tests/ui/test_0051_hostile_tags.py` (pass).
- Screenshots: `tasks/review/contain-long-tag-in-section-header/screenshots/{before,after}-long-tag-{375,768,1440}.png`.
- Known limitation: `break-all` breaks normal multi-word tags at any character when they hit the card edge; only tags wider than the card are affected.



## Review
Round 1: feature, code CHANGES REQUESTED; UI APPROVED. Round 2 (commit 0ec6666): feature APPROVED, code APPROVED, no findings. Reports in `tasks/done/contain-long-tag-in-section-header/reviews/`.
Evidence: `tests/ui/test_0051_long_tag_containment.py` plus `test_0051_hostile_tags.py` 6 passed (reruns hit a CDN 30 s `Page.goto` timeout; rerun passed); visibility tests failed before the fix (chip right edge 1694 px against card edge 1424 px at 1440 px) and pass after. Screenshots before and after at 375, 768 and 1440 px in `tasks/done/contain-long-tag-in-section-header/screenshots/`.
Merge: template renumbered 72 -> 75 (upgrade was at 74), changelog kept oldest first. ADR 0051 not amended (frontmatter lists it as context only).
Follow-ups: `contain-long-tag-in-contents-panel-chip` (Contents panel chip still clipped at 1440 px). Pre-existing note: at 375 px the tag editor popover can extend past the viewport edge (not filed).
