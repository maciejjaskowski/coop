---
ui_principle: Clean slate
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: medium
priority: P2
---

# Fix failing test for empty default sections near the top

## Problem
`tests/ui/test_sticky_thread_header_and_toc_scroll_spy.py::test_empty_default_sections_start_collapsed_and_first_real_section_is_near_top` fails on upgrade (first real section at 537.25 px, expected under 400). Found while merging put-listener-stop-control-in-sticky-thread-bar; not caused by it.

## Evidence
- [ ] The test passes, or the layout change that moved the section is found and the bound is justified.

## Acceptance criteria
- Finding from the put-listener-stop-control-in-sticky-thread-bar review (see tasks/done/put-listener-stop-control-in-sticky-thread-bar/reviews/).

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation
- Cause: ADR 0056 added controls above the first section (Start fresh agent row with its hand-over help text, Agent instructions row). The first real section ("Looks good") moved from under 400 px to 537 px at 1280x720. The layout change is intended; the fixed bound of 400 px was stale.
- Changed: `test_empty_default_sections_start_collapsed_and_first_real_section_is_near_top` now asserts the first real section heading (`summary`) ends inside the viewport (`page.viewport_size["height"]`), which is the user-visible intent. The `FIRST_REAL_SECTION_MAX_TOP_PX` constant is removed.
- Tests: `tests/ui/test_sticky_thread_header_and_toc_scroll_spy.py` alone, 42 passed. Mutation (archive copy): dropping `data-default-collapsed` from the details markup makes the test fail, twice.
- Open questions: the mutant is caught by the existing collapsed assertions first; the viewport assertion alone is not shown to fail on a plain extra-height mutant.
- Limits: the bound depends on the 720 px viewport height of `open_thread` in this test.

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (tests only, no markup). Reports in `tasks/done/ui-test-gaps/reviews/`.
Outcome: APPROVED in round 1 (batch `ui-test-gaps`, 5 tasks). No nits.
Merge: `upgrade` merged into the branch; CSV regenerated.
