---
ui_principle: View Utilization
adr: []
findings: []
severity: medium
---

# Raise Send button touch target

## Problem
The Send button is 66x38 px, below the 44 px touch-target height recommended for phones.
`agents/REVIEW_UI.md` now has a Touch target principle (owner approved, 2026-12-06). This task is a finding under that principle.

## Acceptance criteria
- [x] At 375 px the Send button is at least 44 px high.
- [x] Layouts at 768 and above do not change, or the change is justified.

## Test plan
- UI test: at 375x800, Send button height >= 44 px.

## Implementation

What changed:
- `_template/doc.html` (v68): the Send button gets Tailwind `max-md:min-h-[var(--touch-target-phone)] max-md:min-w-[var(--touch-target-phone)]` (44px) on the button. Wider layouts do not change.
- `agents/ui-inventory.md`: Commenting section documents the rule.
- `tests/ui/test_send_button_layout.py` (renamed from `test_send_button_visible_at_375.py`): new tests for 375, 767, 768 and 1280 px.

Measured Send button size (getBoundingClientRect, width x height px):

| Viewport | Before | After |
|---|---|---|
| 1280 | 66.5 x 38 | 66.5 x 38 |
| 375 | 66.5 x 38 | 66.5 x 44 |

Screenshots (viewed): `screenshots/before-375.png`, `after-375.png`, `before-1280.png`, `after-1280.png`. At 375 the textarea grows with the button (flex stretch) and the row stays inside the viewport. At 1280 nothing changed.

Tests:
- `test_every_send_button_is_a_phone_touch_target` fails without the fix (height 38) and passes with it.
- `test_send_button_height_follows_the_comment_box_at_desktop_width` guards the 1280 layout.
- Also run: see the commit report (sticky thread header file, persist_drafts, backend suite).

Open questions / limits: Tailwind `max-md` is max-width 767 px, so exactly 768 px keeps the old size. `agents/REVIEW_UI.md` says "<= 768 px" for touch widths: the difference is 1 px. Proposed to the owner: REVIEW_UI.md stays unchanged (owner file); see `## Open question`. Other small controls (`+tag`, and so on) stay as separate findings.

## Open question

Should `agents/REVIEW_UI.md` (Touch target principle) say "< 768 px" instead of "<= 768 px" for touch widths, to match Tailwind `max-md` (max-width 767 px) used by the template? Or should the template use a custom 768 px breakpoint? This task does not edit REVIEW_UI.md.

## Review
Three rounds. Final: feature reviewer APPROVED, UI reviewer APPROVED (commit 894d871), code reviewer APPROVED in round 3 (commit 05c13e8). Reports in `tasks/done/raise-send-button-touch-target/reviews/`; screenshots and measurements in `tasks/done/raise-send-button-touch-target/screenshots/`.
- Template version: v68 (renumbered at merge; upgrade was at v67).
- The open question about `agents/REVIEW_UI.md` ("<= 768 px" versus "< 768 px") stays open for the owner.
