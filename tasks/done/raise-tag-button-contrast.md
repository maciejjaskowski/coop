---
ui_principle: Contrast
adr: []
findings: []
severity: low
---

# Raise the +tag button text contrast

## Problem
The `+tag` button text uses slate-400, about 2.6:1 on white. WCAG AA needs 4.5:1 for normal text. Seen by the UI reviewer of `raise-toolbar-button-touch-targets`.

## Acceptance criteria
- [ ] The `+tag` button text contrast is at least 4.5:1.
- [ ] The look of the other tag controls stays consistent.

## Test plan
- UI test: computed colour of the `+tag` button against its background >= 4.5:1.

## Implementation
- `_template/doc.html` v88: the `+tag` button text is `text-slate-600` (about 7.6:1 on white) instead of `text-slate-400`; hover (`indigo-600`) and the other tag controls are unchanged.
- New UI test `tests/ui/test_0051_tag_button_contrast.py`: computes the contrast ratio from the real computed text and background colours at 375, 768 and 1440 px; needs at least 4.5:1. It failed before the fix and passes after.
- `agents/ui-inventory.md` documents the colour.
- Screenshots: `tasks/review/raise-tag-button-contrast/screenshots/` (375, 768, 1440).

## Review
Round 1: feature reviewer APPROVED, code reviewer APPROVED, UI reviewer's report is not an approval for the 768 px touch-target point (see below). Reports in `tasks/done/raise-tag-button-contrast/reviews/`; screenshots in `tasks/done/raise-tag-button-contrast/screenshots/` and `screenshots-ui/` (reviewer).
- Template version: v88 (the branch already had v88; upgrade was at v87, so max+1 needed no change).
- Open point, owner decision pending: the `+tag` button touch target at 768 px (phone minimum 44 px applies below 768 px only). The orchestrator treats it as non-blocking. The UI report is not an approval for that point.
Non-blocking follow-ups (task `raise-remaining-slate-400-text-contrast`):
- Remaining `slate-400` text: `+ new action`, the pencil `edit` control, "Click to add a comment".
- The tag popover input placeholder is `gray-400`, about 2.5:1 on white.
- The contrast helper in the test does not blend alpha colours.
