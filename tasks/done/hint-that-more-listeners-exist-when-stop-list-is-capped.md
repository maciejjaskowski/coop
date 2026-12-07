---
ui_principle: No lost communication
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
---

# Hint that more listeners exist when the stop list is capped

## Problem
The Listener list on the thread page has a capped height and scrolls inside. With many agents at 768 px and below only about 2 entries show, with no count or fade, so the user cannot tell more agents exist (UI review 2 finding 2, UI review 3 finding 2).

## Evidence
- [ ] A count or a fade shows when the list holds more entries than fit; UI test with 20 listeners at 375 and 1440 px.

## Acceptance criteria
- Finding from the stop-agent-from-the-thread review (see tasks/done/stop-agent-from-the-thread/reviews/).

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation

- What changed: new `#doc-listeners-more` line under the capped Listener list in `_template/doc.html`. `updateListenersMoreHint()` shows the catalog text `listeners.more_hint` ("Agents: N. Scroll the list to see all." / "Agentów: N. Przewiń listę, aby zobaczyć wszystkich.") only while `#doc-listeners` scrolls (scrollHeight beyond clientHeight by more than `LISTENERS_OVERFLOW_TOLERANCE_PX`). It runs after every `renderListeners()` (so also on a language switch) and on window resize. Text is set with `textContent`. Template version 125 with history entry; `agents/ui-inventory.md` section 18 note.
- Tests: `tests/ui/test_0011_0056_stop_agent_from_the_thread.py` (30 passed): 20 listeners at 375 and 1440 px show the hint, 2 listeners show none, Polish text, hint hides after stopping down to one. Backend `pytest -q -p no:tach --ignore=tests/ui` and `tach check` ok. Mutation (overflow test forced to false): 4 new tests fail.
- Screenshots: `screenshots/capped-375-en.png`, `capped-1440-pl.png`.
- Open questions: count only, no fade; a fade would need a scroll-position listener. The hint stays while overflowing, also when scrolled to the end.
- Limits: the hint does not say how many entries are hidden, only the total count.

## Rework round 1
- MEDIUM fixed: `updateListenersMoreHint()` now compares the bottom of the list's last child (relative to the list's client box, plus scrollTop) with `clientHeight`; padding no longer causes a false positive. New UI tests `test_adr_0056_hint_stays_hidden_when_every_agent_is_visible_in_the_capped_list` (375 px with 3 and 4 listeners, 768 px with 6). Mutation check (old scrollHeight formula, minimal copy, run twice): all 3 cases fail both times. Note: 20 listeners at 1440 px fit in two rows, so the hint is correctly hidden there; `MANY_LISTENERS` is now 60 so the clipped cases hold at 375 and 1440 px.
- LOW: `listeners.more_hint` and `listeners.stop_all` added to the catalog keys in `agents/ui-inventory.md`; dangling "Resolve save error note" reference removed.
- LOW: new test constants moved into the top constants block; `HeldStateResponse.wait_until_held` now has a timeout.
- Nit (Polish failed-stop message breaking inside the agent id) not done: the id is part of a catalog string, no trivial CSS-only fix.
- Results: backend 616 passed, tach ok, UI file 37 passed.

## Review
- Rounds: 2 (batch listener-stop-ux). Round 1: feature APPROVED, code APPROVED, UI CHANGES REQUESTED (hint false positive: padding made scrollHeight 100 against clientHeight 96 at 375 px with 3-4 agents). Rework 8f2981b measures the last child bottom against the list client box. Round 2: feature, code and UI all APPROVED.
- Findings: Round 1 UI MEDIUM: the hint appeared when every agent was visible (padding). Fixed in 8f2981b; round 2 checked 90+ cases in en and pl, 0 mismatches. Low: the hint shows the total agent count, not the hidden count (follow-up, P3); no test for the resize recheck (follow-up, P3); `COMPACT_TOUCH_TARGET_PX` duplicates the CSS variable (follow-up, P3); the long `contentBottom` one-liner should become a named helper (follow-up, P3).
- Outcome: approved. Template v118 renumbered to v125 at merge.
- Reports in `tasks/done/listener-stop-ux/reviews/`, screenshots in `tasks/done/listener-stop-ux/` (`screenshots-ui1/`, `screenshots-ui2/`) and `tasks/done/hint-that-more-listeners-exist-when-stop-list-is-capped/screenshots/`.
