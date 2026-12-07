---
ui_principle: Accessibility
adr: []
findings: []
severity: low
---

# Investigate controls flagged as covered in the Tab walk at 375 px

## Problem
In the UI review of `collapse-controls-and-persisted-state` the Tab walk flagged the add-column-left, add-column-right and "Looks good" buttons at 375 px as covered by the sticky bars. This was not investigated. It may be a false positive of the `elementFromPoint` check or a real WCAG 2.4.11 defect.

## Acceptance criteria
- [x] Reproduce the walk at 375x800 and say if each flagged control is really covered when focused.
- [x] If real: the focused control is fully visible below the sticky bars (`scroll-padding-top` or layout fix).
- [x] If false positive: record why, in this task.

## Test plan
- UI suite: Tab through all controls at 375 px and assert each focused control is not under `#thread-bar` or `#pinned-note`.

## Notes
- Reports: `tasks/done/collapse-controls-and-persisted-state/reviews/review-all-2.md`, `review-ui-1.md`.

## Implementation
Verdict: false positive. No product change, so `_template/doc.html` and its version stay as they are.

Reproduction at 375x800 (also 768x800 and 1280x720), with a pinned shared note so both `#thread-bar` and `#pinned-note` are stuck. A Tab walk and a Shift+Tab walk of 120 stops each check every focused control two ways: its rectangle must not intersect either bar, and `elementFromPoint` at its centre must return the control itself or a related node. `add-column-left`, `add-column-right` and the `looks-good` action buttons are never covered. After each focus the page scrolls them below the bars, because of `html { scroll-padding-top: var(--sticky-clearance) }`.

Why the earlier walk flagged them: it counted stops that are not page controls under the bars.
- `toc-select` and the `Shared note` toggle sit inside the sticky bars, so their rectangle always meets a bar.
- When Tab leaves the last control, focus lands on `body`, whose rectangle (top about -4292) spans the viewport and meets the bars.
These stops are now excluded as inside-bar or non-measurable.

Guard test: `tests/ui/test_tab_walk_controls_not_covered_by_sticky_bars.py` (6 cases: 3 widths x Tab and Shift+Tab).

Mutation result (measured, with `scroll-padding-top` removed): the 3 Shift+Tab cases fail (`Edit`, `+tag` and section summaries are reported covered); the 3 Tab cases still pass. Forward Tab moves focus down into the visible area, so the Tab cases do not guard the rule. They stay as a regression guard that the walk reaches `looks-good`, `add-column-left` and `add-column-right` and that none of them is covered. The scroll-padding guard is the Shift+Tab direction.

Screenshots in `tasks/review/investigate-covered-controls-in-tab-walk/screenshots/` use one fixture (the test document, 375x800) and the same stop (45th Shift+Tab press, the `Edit` button of the shared note):
- `before-shift-tab-375.png`: `scroll-padding-top` removed; `Edit` is hidden behind the bars.
- `after-shift-tab-375.png`: current page; `Edit` is visible below the bars.

Follow-ups: none.


## Review
Round 1: CHANGES REQUESTED (before and after screenshots were identical; weak Tab cases). Round 2 (commit 1a30a0d): feature APPROVED, code APPROVED, UI APPROVED. Reports in `tasks/done/investigate-covered-controls-in-tab-walk/reviews/`.
Verdict of the investigation: false positive, no product change (`_template/doc.html` and its version untouched).
Evidence: guard test `tests/ui/test_tab_walk_controls_not_covered_by_sticky_bars.py` 6 passed; reviewer's independent walk (200 stops, 3 widths, long titles, pinned note): 0 violations. Mutation (`scroll-padding-top` removed): the 3 Shift+Tab cases fail; the Tab cases pass (the 1280 px Tab case failed once, so it is at most flaky under mutation). Backend 328 passed, 1 skipped. Screenshots `before-shift-tab-375.png` and `after-shift-tab-375.png` differ and show the covered and visible `Edit` button.
Non-blocking: the page opened before `try` in the walk helper leaks if `goto` fails.
