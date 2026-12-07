---
ui_principle: Clean slate
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
---

# Keep the listener stop control reachable while scrolling

## Problem
The listener line and its stop buttons sit in the non-sticky header and scroll away. After scrolling a long thread the user must scroll to the top to stop an agent (UI review 1 finding 4, accepted as optional).

## Evidence
- [ ] A compact indicator or stop control stays in the sticky thread bar; UI test at 375 and 1440 px.

## Acceptance criteria
- Finding from the stop-agent-from-the-thread review (see tasks/done/stop-agent-from-the-thread/reviews/).

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation
- Template v116 (`_template/doc.html`): new `#thread-bar-stop-listeners` at the right end of the sticky `#thread-bar` (bar is now a row; title and purpose rows in `#thread-bar-text`). Shows stop glyph plus Listener count, hidden when none listens, stops every Listener via the existing `POST /api/listeners/clear` (`stopAllListeners` reuses `stopListener`). aria-label names the agent for one Listener, the count for several. Disabled while a stop call runs; after the last stop focus goes to the search box. 44 px at <=768 px, indigo focus ring.
- Catalog: new key `listeners.stop_all` in en and pl.
- Docs: `agents/ui-inventory.md` (thread bar and Listeners sections).
- Tests: `tests/ui/test_0011_0056_stop_listener_in_sticky_thread_bar.py` (12 tests: visible after scroll at 375 and 1440, stops all, hidden when none, count and labels, pl, overflow/touch/bar height at 375/768/1440, focus ring, disabled during call, focus after last stop). Mutation-checked (9 mutants, each failed twice): all caught after adding the focus colour and disabled tests.
- Results: new file 12 passed; stop-agent file 21 passed; sensitive-note-in-bar 13 passed; tab-walk 6 passed; sticky-header file 41 passed, 1 failed (`test_empty_default_sections_start_collapsed_and_first_real_section_is_near_top`, also fails on `upgrade`, not caused by this task). Backend 505, scripts 151, bridges 112 passed; `tach check` clean.
- Screenshots: `screenshots/{en,pl}-{1440,375}.png`.
- Open questions: the bar control stops all Listeners at once (no per-agent choice); per-agent stop stays in the header list. CONTEXT.md and architecture.md need no change.
- Limits: at 375 px the select and breadcrumb truncate harder to leave room for the control.

## Review
- Rounds: 1 (feature, code, UI). Final verdicts: feature APPROVED r1, code APPROVED r1, UI APPROVED r1 (commit 6b74e0b).
- Findings (all low or info, none blocking): the bar control is a bare "stop glyph + count" and can read as a status count, not a button (UI 1, filed as follow-up); stop-all has no per-agent choice or confirmation (deliberate, per-agent stop stays in the header); Safari does not focus buttons on click so focus does not move to the search box there (keyboard unaffected); no visibility test at 768 px; `stopAllListeners` relies on `stopListener` mutating the global `lastListeners`; module docstring and duplicate `title`/`aria-label` nits.
- Outcome: approved. Merge renumbered the template version claim from v110 to v116 (upgrade was at v115). The pre-existing failure `test_empty_default_sections_start_collapsed_and_first_real_section_is_near_top` also fails on upgrade; filed as follow-up.
- Reports in `tasks/done/put-listener-stop-control-in-sticky-thread-bar/reviews/`, screenshots in `tasks/done/put-listener-stop-control-in-sticky-thread-bar/`.
