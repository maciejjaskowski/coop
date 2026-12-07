---
ui_principle: View Utilization
adr: []
findings: []
severity: low
---

# Raise the Auto-open on new reply checkbox touch target

## Problem
The "Auto-open on new reply" checkbox is 16x16 px at 375 px, below the 44 px phone touch target. Seen by the UI reviewer of `raise-toolbar-button-touch-targets`. See that task for the same fix on the toolbar buttons.

## Acceptance criteria
- [ ] At 375 px the checkbox and its label form a hit area of at least 44x44 px.
- [ ] Layouts at 768 and above do not change, or the change is justified.

## Test plan
- UI test: at 375x800, the hit area box >= 44x44 px.

## Implementation
- `_template/doc.html` (v84, was v83): the `Auto-open on new reply` label (new id `auto-open-on-reply-label`, wraps the checkbox) gets `max-md:min-h-[var(--touch-target-phone)] max-md:min-w-[var(--touch-target-phone)]`, the same classes as the Send and toolbar buttons. The label is already `inline-flex`, so min size applies. The 16 px checkbox does not grow; a click anywhere in the label toggles it. Wider layouts do not change.
- `agents/ui-inventory.md`: toolbar section documents the rule.
- `tests/ui/test_auto_open_checkbox_touch_target.py`: label >= 44x44 at 375 and 767 px; click on the label corner toggles the checkbox; 768 and 1440 px keep the 24 px height; no horizontal overflow at 375.

Measured label box: at 375 px it is now at least 44x44; at 768 and 1440 px it is unchanged (24 px high).

Screenshots (`screenshots/`): `before-` and `after-` at 375, 768 and 1440 (`-toolbar.png`).

Tests:
- New file: 2 failed before the fix (375 and 767 px), 6 passed after.
- Mutation (max-md classes removed): the 375 and 767 px tests fail.
- `test_toolbar_button_touch_targets.py`: 21 passed. Backend: 370 passed.

Limits: `max-md` is max-width 767 px, so at exactly 768 px the label keeps its desktop size. This is an open owner decision, the same as for the Send, toolbar and +tag tasks. Template v84 may need renumbering at merge.

## Review
Round 1: feature APPROVED, code APPROVED, UI report CHANGES REQUESTED for ONE point only. Reports in `tasks/done/raise-auto-open-checkbox-touch-target/reviews/`.
Honest notes: at exactly 768 px the checkbox stays at desktop size, because `max-md` stops at 767 px. The orchestrator treats this as non-blocking; the owner decision is pending. The UI report is not an approval.
