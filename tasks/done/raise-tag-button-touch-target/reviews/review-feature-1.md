# Feature review, round 1: raise-tag-button-touch-target (commit 4379f41)

Verdict: APPROVED

## Acceptance criteria
- [x] At 375 px the `+tag` button is at least 44x44 px. The new test checks 375 and 767 px. It passes.
- [x] Layouts at 768 and above do not change. The classes are all `max-md:`. The test checks that `min-width` and `min-height` are `0px` at 768 and 1280 px. It passes.

## Checks run
- New UI test alone: 4 passed.
- Mutation (git archive copy, the `max-md` classes removed): 2 failed (375 and 767), 2 passed. The test catches the regression.
- Other UI files, one at a time, all pass: test_0051_long_tag_containment (4), test_0051_hostile_tags (2), test_0051_section_tab_titles_and_ids (5), test_send_button_layout (7), test_wide_screen_utilization (19), test_sticky_thread_header_and_toc_scroll_spy (42), test_tab_walk_controls_not_covered_by_sticky_bars (6), test_collapse_controls_and_persisted_state (35).
- Same approach as `raise-send-button-touch-target`: `max-md`, `var(--touch-target-phone)`, and a 767/768 boundary test. The change is consistent.
- `agents/ui-inventory.md` documents the rule. The screenshots exist.

## Findings
1. Note only: template version is v77, but `upgrade` is v75 and another branch is v76. The merge agent must renumber. The comment text in the header also says v77.
2. Minor: the Implementation section says "`tests/ui` run in full: see commit report". No result is written there. The files that touch tags and the toolbar pass (see above). No action needed for approval; the orchestrator may ask for the real result in the done file.
3. Note: the test measures only visible buttons (`offsetParent`). This is fine for the task.
4. Environment note: the UI tests hang inside the Claude sandbox. They need to run outside it.
