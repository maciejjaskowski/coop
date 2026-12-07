# Re-review 2 (feature + code + UI): collapse-controls-and-persisted-state (commit 7f0d3bc on 38c2073)

Overall: APPROVED (optional nits only).

Evidence: all `-m ui` files run one by one (Playwright, real Chrome): 0017_offline_outbox 2, 0017_persist_drafts 15, 0017_sent_comment_rendering 3 deselected (no ui marker), 0036_0041 8, 0049 3, 0050 9, 0051 8, auto_growing 6, collapse_controls 35, contents_panel 6, sticky_thread_header 42: all pass. `.venv/bin/python -m pytest -q -p no:tach`: 283 passed, 1 skipped (outside sandbox).
ToC test proof: in a scratch copy (/tmp/claude/rr2/scratch, worktree untouched) with the line `requestedSectionId = sectionId;` removed, `test_toc_click_names_the_clicked_section_when_everything_is_collapsed_adr_none` FAILS; with the fix it passes. The test guards the fix.
Screenshots (uncommitted): tasks/review/collapse-controls-and-persisted-state/ui2/ (`*-toc-collapsed.png`, `*-tail-collapsed.png`, `*-controls.png` at 1440/1280/768/375). Throwaway hub on 8212, stopped by PID.

## Feature: APPROVED
Round-1 items:
1. Collapse all overwrote `seen`: FIXED (`setSectionsCollapsed` keeps previous `seen` when collapsing). Real Chrome: reply on collapsed section gives dot; Collapse all + reload keeps dot (1); Expand all + reload clears it (0). Test added.
2. Corrupt storage: FIXED. 7 bad values (42, true, {"a":1}, null, [1,2], "x", {bad) x 3 keys (collapse, reply-fold, autoOpen) in real Chrome: all 7 sections render, no page errors. 21 parametrized tests added.
3. Missing hide-outdated tests: FIXED (done tag, finished + unread stays open, General/Artifacts excluded, finished + dot skipped).
4. Behaviour change for General/Artifacts: now documented in ui-inventory 4.3 (dot, intended); product-owner confirmation still open (not blocking).
5. ui-inventory 4.3 broken sentence: FIXED.
6. Global auto-open key: now documented (ui-inventory 12.1).
Open product question (unchanged): "outdated" = finished or `done` tag; option A kept, recorded in CONTEXT.md as awaiting the owner.
New behaviour: ToC click with everything collapsed names the clicked section for all 8 entries (General, Artifacts, Notatka wspolna, Plan, Design, Metrics, Finished work, Rollout) at 1440, 1280, 768, 375 (breadcrumb, aria-current and select all agree; target top about 104 px, below the sticky bars).
Optional F1: `hasUpdatedDot` reads the rendered DOM, so Hide outdated depends on render state; fine today.

## Code: APPROVED
Round-1 items:
1. Click-position constant: FIXED (`SUMMARY_CLICK_POSITION`).
2. `wait_for_timeout(100)`: FIXED (none left in the file).
3. `- 1` tolerance: FIXED (`STICKY_TOLERANCE_PX`).
4. Hard-coded `#e11d48`: moved to CSS variable `--updated-dot-color` in `:root` (one named place; acceptable).
5. CONTEXT.md: FIXED (Updated dot, Outdated section, Fold (a reply), Auto-open on new reply; "unread dot" listed under Avoid).
6. Shape validation: FIXED (`loadCollapseState`, `foldedReplyIds`).
7. `seen` on collapse: FIXED.
8. ui-inventory 4.3: FIXED. 9. Missing tests: FIXED.
Checklist: no comments added in JS or Python; no magic constants in new JS (`SCROLL_BOTTOM_EPSILON_PX` reused) or new tests; version 58 header present; prd, ui-inventory (including pending ToC request) and CONTEXT.md in sync; tests keep `pytestmark ui` and `_adr_none`.
Optional nits:
- N1. `agents/prd.md:319-321`: the edited sentence has an uneven line wrap (one very long line); reflow.
- N2. `tests/ui/test_collapse_controls_and_persisted_state.py` (hide-outdated test): reaches into page internals (`lastState`, `unreadReplyIds`), and `mark_done_tag` writes state.json directly; works, but couples the test to internals.

## UI: APPROVED
Round-1 items:
1. Corrupt fold key hid sections: FIXED (verified in Chrome and by tests).
2. ToC click vs scroll-spy when all collapsed: FIXED (see Feature). No regression of sticky behaviour on a doc with Big One / Big Two / Tiny Last (1440, 768, 375): click Tiny Last at bottom names Tiny Last; click Big Two and Big One correct; scroll sweep 0..5700 gives General, Notatka, Big One, Big Two in order; wheel up from bottom gives Big Two, wheel down gives Tiny Last; PageDown keeps the right name; Collapse all, click Big Two, Expand all, scroll to bottom (script scroll, no input) gives Tiny Last (no stuck request); no page errors.
   Residual (not blocking): while the page cannot scroll further, a requested section that stays visible is kept until wheel/touch/key input or it leaves the view, so a scrollbar drag alone may keep it; it self-heals when the section leaves view.
3. Hit areas: Fold button 32.4x24 (was 20.8x20), control buttons 26 px high (was 22), checkbox 16x16 with a 160x24 label: all >= 24.
Keyboard: 89-stop Tab walk with elementFromPoint at 1440/1280/768/375: nothing from this feature sits under the sticky bars. Pre-existing and outside this task: `add-column-left/right` buttons (all widths) and "Looks good" buttons (375) report as covered; not investigated.
No horizontal overflow (scrollWidth equals viewport at all four widths). No page errors. Default-collapsed General/Artifacts, draft restore opening only its own section, and persisted manual collapse over reloads are covered by passing tests (collapse_controls and sticky_thread_header suites).
