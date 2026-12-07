---
ui_principle: View Utilization
adr: [none]
findings: []
severity: low
---

# Raise the toolbar button touch targets

## Problem
The toolbar buttons are 26 px high, below the 44 px touch target recommended for phones. Affected buttons: "+ Column left", "+ Column right", "Collapse all", "Expand all" and "Hide outdated". See `raise-send-button-touch-target` for the same problem on the Send button. Found in the review of `wide-screen-utilization`.

## Acceptance criteria
- [x] At 375 px each of the five toolbar buttons is at least 44 px high and wide.
- [x] Layouts at 768 and above do not change, or the change is justified.
- [x] The toolbar still fits at 375 px with no horizontal scroll.

## Test plan
- UI test: at 375x800, the box of each of the five buttons is >= 44x44 px.
- UI test: at 1440, the buttons keep their height.

## Implementation
- `_template/doc.html` (v72): the five toolbar buttons (`#add-column-left`, `#add-column-right`, `#collapse-all`, `#expand-all`, `#hide-outdated`) got `max-md:min-h-[var(--touch-target-phone)] max-md:min-w-[var(--touch-target-phone)]`, as the Send button has (v68). Below 768 px each is at least 44x44 px. From 768 px the buttons keep their 26 px height. No new constants; the changelog has a v72 entry (merge agent renumbers).
- `agents/ui-inventory.md` section 5 documents the new classes.
- Tests, `tests/ui/test_toolbar_button_touch_targets.py`: written first, 10 failed before the fix (height 26 px at 375 and 767). After the fix, at 375 and 767 each button is >= 44x44, at 768 and 1440 each keeps 26 px, and the page has no horizontal overflow at 375.
- Sticky bars: the toolbar is in normal flow (`#new-section-panel`), not in `#thread-bar` or `#pinned-note`, so `--sticky-clearance` is unchanged. `test_sticky_thread_header_and_toc_scroll_spy.py` was run.
- Screenshots: `tasks/review/raise-toolbar-button-touch-targets/screenshots/` (`before-` and `after-` at 375, 768, 1440; `-toolbar.png` is the toolbar only, `-page.png` the full viewport). At 375 the toolbar wraps onto two rows.

## Review
Round 1 (commit e0715c8): feature APPROVED, UI APPROVED, code CHANGES REQUESTED. Code finding 1 (template version stale: v72 while upgrade was at v75) is resolved by renumbering at merge: v72 -> v78 (upgrade was at v77), `agents/ui-inventory.md` now says "template v78". No other findings. Reports in `tasks/done/raise-toolbar-button-touch-targets/reviews/`.
Evidence: `tests/ui/test_toolbar_button_touch_targets.py` 21 passed; `test_sticky_thread_header_and_toc_scroll_spy.py` 42 passed; backend 349 passed; mutation (max-md classes removed from `#collapse-all`) fails 2 tests. Measured at 1440/1280/768/767/375: all five buttons at least 44x44 below 768 px, desktop boxes identical to `upgrade`, no horizontal overflow, toolbar wraps 3+2 at 375. Screenshots in `tasks/done/raise-toolbar-button-touch-targets/screenshots/`.
Merge: changelog kept oldest first (v72-v77 from upgrade, then this change as v78).
Follow-ups: `raise-auto-open-checkbox-touch-target` (16x16 at 375), `raise-tag-button-contrast` (+tag slate-400 about 2.6:1).
