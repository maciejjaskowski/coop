# Feature review 1: index-phone-and-i18n-polish (v118-v120 + index.html)

Verdict: APPROVED

Evidence: backend 634 passed; scripts 170 passed, 2 failed (test_repository_csv_rows_match_todo_files and test_repository_csv_is_current, same known stale-CSV cause, merge agent regenerates); scripts/bridges 117 passed; tach ok. UI files run one at a time: server_rendered_pages 28 passed (first run showed 19 fixture errors under load, clean on rerun), shared_note_relative_age 8 passed, landing_page_phone_width 12 passed. Mutants (git archive copy, each run twice, same result twice): versionLabel instead of versionRangeLabel -> 2 fail; relativeTimeLabel in banners -> 4 fail; resize listener disabled -> 1 fail (crossing test only); language not stored -> 2 fail.

Per task:
1. Polish inflection: PASS. "Zmiany od wersji 1 do bieżącej"; English and version list labels unchanged.
2. Banner without 0h00: PASS. Saved label and both banners use updatedAgoLabel; relativeTimeLabel kept for list rows.
3. Re-collapse on resize: PASS with deviation (see F1, F2).
4. Language switcher: PASS. Follows the human decision: one global setting, gear + panel on index.html only, archive and 404 have no control, same localStorage key, relabels without reload, catalog labels en+pl, Escape closes and returns focus.

Findings
F1 (low, accept): resize + #phone-layout-probe instead of matchMedia change event. Acceptable: behaviour is the same, and it keeps Tailwind max-md the only definition of the breakpoint (previous task's goal). Task acceptance text names matchMedia; orchestrator should amend the wording. Coverage nit: only 1 of 4 new tests fails when the listener is removed (the others pass without it); the crossing test pins it.
F2 (low): entering phone layout with no thread open forces the list OPEN (applyLeftPaneCollapsed(Boolean(currentSlug)) = false), it does not "apply the stored choice" as the task Implementation says; ui-inventory says "stays as it is". Behaviour is sensible (nothing to show otherwise); fix the Implementation wording. Pinned by a test for the open case only.
F3 (low, accept): an open thread iframe is not live-updated on a switch, and an already-shown slug-shortened notice stays in the old language. Task text requires "stored language carries over to doc/archive/404" (satisfied on next load), so within scope. Visible inconsistency (list in pl, thread in en until reload): file a follow-up (storage listener in doc.html).
F4 (low, accept): 32px vs 44px uses max-[768px] while layout is max-md (767). At exactly 768 px the layout is tablet but targets are 44 px: matches the task text ("44 px at 768 px and below") and is documented in ui-inventory 1.1a. Not inconsistent, but it is a second hard-coded 768 (see code review C1).
F5 (info): saved label does not tick while the page is open (pre-existing); age loses hour precision ("1h ago"): accepted by task.
