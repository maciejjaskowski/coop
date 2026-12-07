---
ui_principle: Visual consistency
adr: [adr/0054-full-i18n-message-catalog.md]
findings: []
severity: low
---

# Soften the radius of a wrapped chip in the contents panel

## Problem
A chip in the contents panel uses `rounded-full`. When its text wraps to 7 lines, the shape is drawn as an oval instead of a pill. Seen by the UI reviewer of `i18n-language-switcher`.

## Acceptance criteria
- [x] A chip that wraps to several lines has a rounded rectangle, not an oval, at 375, 768 and 1440 px.
- [x] A single-line chip looks the same as before.

## Test plan
- UI test: render a chip with a long label, assert the computed border radius is not larger than half of one line height; screenshot at 375, 768 and 1440 px.

## Implementation
- `_template/doc.html` (version 92): the status, silent-status and tag chips of a contents row use the `.toc-chip` class instead of `rounded-full`. Its line height is `--toc-chip-line-height` (1.25rem, the former inherited line height) and its radius is half of that. A one-line chip is still a pill; a wrapped chip is a rounded rectangle.
- Test: `tests/ui/test_0054_wrapped_chip_radius_in_contents_panel.py` (computed radius of a wrapped chip is at most half a line height, a short chip radius is at least half its height, at 375, 768 and 1440 px). The contents panel is hidden below 1280 px, so the wrapped height is asserted at 1440 px only.
- Screenshots: `tasks/done/soften-wrapped-chip-radius-in-contents-panel/screenshots/` (375, 768, 1440).
- `agents/ui-inventory.md` section 4.5 updated.

## Review
Round 1: feature APPROVED, code CHANGES REQUESTED (test docstring named the wrong ADR title), UI APPROVED. Round 2: code CHANGES REQUESTED (orchestrator; the fix left placeholder text "(task adr label)" in the docstring). Round 3: code APPROVED (orchestrator, narrow re-check on 088e7ee; docstring reads "ADR 0054 (full i18n message catalog)"). Reports in `tasks/done/soften-wrapped-chip-radius-in-contents-panel/reviews/`; implementer screenshots (`wrapped-chip-*`) in `screenshots/`, the UI reviewer's set (toc-*, page-*, focus-*, metrics.json) in `screenshots-ui/`.
Merge: `upgrade` was merged into the branch. Conflict in `_template/doc.html` (header and history comment): the task's v92 was renumbered to v96 (upgrade was at v95); upgrade's v92 to v95 history entries kept, the task's entry added as v96. The test's `SCREENSHOT_DIR` now points to `tasks/done/<task>/screenshots` because the review folder no longer exists after the move. The template header reads v96.
Non-blocking follow-ups:
- Silent-status chip contrast 4.34:1 (`text-slate-500` on `bg-slate-100`): `raise-silent-status-chip-contrast`.
- In pl the status chips ("Finished", "Queued") and the silent chip stay in English: `localize-status-and-silent-chip-labels`.
- Section-body tag chips still use `rounded-full` and look like ovals when wrapped: `section-body-tag-chips-use-rounded-full`.
- Below 1280 px the contents panel is hidden, so the pill assertion is vacuous at 375 and 768 px; the wrapped-radius assertion is still real. The 1440 px case guards the behaviour.
- The 768 px touch-target point is the known issue (owner decision).
