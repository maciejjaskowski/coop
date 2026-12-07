---
ui_principle: Reliability
adr: []
findings: []
severity: low
---

# A click at the same instant as a poll re-render can lose a toggle

## Problem
If the user clicks a section summary at the same moment as the poll re-renders the section, the toggle can be lost (the section returns to its stored state). The window is small, but the user sees the click do nothing.

## Acceptance criteria
- [ ] A toggle made during a re-render is kept (stored state is updated, or the re-render keeps the live `open` state).
- [ ] No change to the collapse-state storage shape.

## Test plan
- UI suite: trigger a re-render and a summary click in the same task (page.evaluate) and assert the section ends in the clicked state, also after reload.

## Notes
- Related code: `applyCollapse` and the toggle handler in `_template/doc.html` (template version 58). Bump the template version if the template changes.

## Implementation
- Cause: a summary click flips `details.open` at once but the `toggle` event is queued. A poll re-render in between rebuilt the section from the stored state, so the click was lost.
- Fix in `_template/doc.html` (template version 67): `commitLiveCollapse(el)` is the former toggle handler body, now shared. `commitLiveCollapseIn(container)` saves every live `open` that differs from `__appliedOpen`. It runs before a section's html is replaced, in `renderSectionsInto()` (update branch) and `selectSectionTab()`. The old element's late `toggle` event then does nothing. Storage shape is unchanged.
- Docs: `agents/ui-inventory.md` section 12.1 updated.
- Tests: `tests/ui/test_collapse_controls_and_persisted_state.py::test_toggle_clicked_in_the_same_task_as_a_rerender_is_kept_adr_none` (open and collapsed start; click and `render()` in one `page.evaluate`; checks DOM, storage and reload). Failed before the fix, passes after. The whole file passes (37 tests).
- Screenshots: `screenshots/before-*.png` (section re-opens after click, lost) and `screenshots/after-*.png` (section stays collapsed).
- Open questions: none. The task text names template version 58; upgrade was at 66, so this is 67 (the merge agent renumbers if needed).
- Known limitations: only the section `details` elements are covered; other re-rendered widgets keep their own state rules.

## Review
Round 1 (commit 0d58655): feature APPROVED, code APPROVED, UI APPROVED. No findings. Reports in `tasks/done/fix-lost-toggle-on-poll-rerender/reviews/`, screenshots in `tasks/done/fix-lost-toggle-on-poll-rerender/screenshots/`.
Evidence: 37 passed in `tests/ui/test_collapse_controls_and_persisted_state.py`; mutation check (both `commitLiveCollapseIn` calls removed) fails the new test both directions; real-mouse race at 375/768/1440, both directions, state kept after reload.
Non-blocking notes:
- No test case for `selectSectionTab` (uses the same helper; low risk).
- By design, a section the user just collapsed can show the red "updated" dot when the same re-render brought new content.
- Template history: this task was v67 on its branch; renumbered to v73 after the merge of `upgrade` (v72).
