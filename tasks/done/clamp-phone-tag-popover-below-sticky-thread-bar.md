---
ui_principle: Touch target
adr: []
findings: []
severity: low
priority: P2
---

# Clamp phone tag popover below sticky thread bar

## Problem
On a phone the fixed tag editor popover is not clamped below the sticky thread bar, so it can be hidden under the bar.

## Evidence
- Non-blocking note from the reviews of batch tag-popover-ui (`tasks/done/tag-popover-ui/reviews/`).

## Acceptance criteria
- [ ] The phone popover stays fully below the sticky thread bar; checked at 375 px with a screenshot.

## Test plan
- Run the affected test file alone; backend `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`.

## Implementation
- `_template/doc.html` (template v128; the merge agent may renumber): `positionTagEditor()` now computes `minTop` from `stickyBarsBottom()` (bottoms of `#thread-bar` and `#pinned-note`) plus `TAG_POPOVER_GAP_PX`, and never sets `--tag-popover-top` above it. `agents/ui-inventory.md` updated.
- Tests: new `test_phone_tag_editor_stays_below_the_sticky_thread_bar` in `tests/ui/test_0051_tag_editor_popover_phone_position.py` (scrolls the +tag button under the bar; file passes 5/5; the new test fails when the clamp is removed). Backend suite: 651 passed.
- Screenshots: `tasks/review/clamp-phone-tag-popover-below-sticky-thread-bar/screenshots/popover-{1440,1280,768,375}.png`. The scenario scrolls the +tag button above the bar. Only 375 px shows a popover (top 60 px, bar bottom 56 px). At 768 px and wider the popover is absolute and not clamped (it slides under the bar with its button, as before).
- Open question: should the 768+ popover also be clamped? The task names the phone only.

## Review
- Round 1: feature APPROVED; UI APPROVED; code CHANGES REQUESTED (test nits only).
- Rework (b0770c9) fixed the test nits; code round 2 APPROVED.
- Outcome: merged into upgrade; template versions renumbered to v127 (language storage event) and v128 (popover clamp). Reports: tasks/done/ui-lang-and-popover-clamp/reviews/.
- Follow-up filed: tasks/todo/clamp-tablet-tag-popover-below-sticky-thread-bar.md (P3).
