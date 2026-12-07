---
ui_principle: Clean slate
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
priority: P2
---

# Test the thread bar stop control is visible after scroll at 768 px

## Problem
The new UI test checks visibility after scroll at 375 and 1440 px only; 768 px has only overflow and touch checks (feature review 1, finding 3).

## Evidence
- [ ] A UI test scrolls a thread at 768 px and finds the stop control visible in the sticky bar.

## Acceptance criteria
- Finding from the put-listener-stop-control-in-sticky-thread-bar review (see tasks/done/put-listener-stop-control-in-sticky-thread-bar/reviews/).

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation
- Changed: `test_stop_control_stays_visible_in_the_thread_bar_after_scrolling_past_the_header` in `tests/ui/test_0011_0056_stop_listener_in_sticky_thread_bar.py` now runs for every entry of `VIEWPORTS` (phone 375, tablet 768, desktop 1440) instead of phone and desktop.
- Tests: that file alone, 13 passed. Mutation (git archive copy): hiding `#thread-bar-stop-listeners` at width 768 only makes the tablet case fail, twice (phone case passes).
- Open questions: none.
- Limits: the mutant uses a CSS media query on exact width 768.

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (tests only, no markup). Reports in `tasks/done/ui-test-gaps/reviews/`.
Outcome: APPROVED in round 1 (batch `ui-test-gaps`, 5 tasks). Low nit: viewport bound weaker than old 400 px and depends on the 720 px viewport.
Merge: `upgrade` merged into the branch; CSV regenerated.
