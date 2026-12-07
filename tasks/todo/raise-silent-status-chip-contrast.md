---
ui_principle: Contrast
adr: []
findings: []
severity: low
priority: P3
---

# Raise the contrast of the silent status chip

## Problem
The silent-status chip (`SILENT_STATUS_CLS`: `text-slate-500` on `bg-slate-100`, 9 px) has a contrast of 4.34:1. WCAG AA needs 4.5:1 for normal text.

## Evidence
UI review 1 of soften-wrapped-chip-radius-in-contents-panel, finding 1: `tasks/done/soften-wrapped-chip-radius-in-contents-panel/reviews/review-ui-1.md`.

## Acceptance criteria
- [ ] `SILENT_STATUS_CLS` uses `text-slate-600` on `bg-slate-100`; contrast is at least 4.5:1.
- [ ] The section-header silent badge (it uses the same constant) gets the same fix.
- [ ] The template version and the changelog are bumped.

## Test plan
- UI test: computed colour of the contents-panel chip and the section-header badge against their background is at least 4.5:1 (helper of `tests/ui/test_0051_tag_button_contrast.py`).

## Notes
- Non-blocking follow-up from the batch 20 merge reviews.
