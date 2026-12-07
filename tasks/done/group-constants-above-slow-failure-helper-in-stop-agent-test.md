---
ui_principle: Consistency
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
priority: P2
---

# Group constants above slow_failure in the stop-agent UI test

## Problem
In tests/ui/test_0011_0056_stop_agent_from_the_thread.py the slow_failure def sits between two constants (ACTIVE_AGENT_JS follows it with no blank line) (code review 5 nit).

## Evidence
- [ ] Constants are grouped above the helper, with blank lines between definitions; the UI file still passes.

## Acceptance criteria
- Finding from the stop-agent-from-the-thread review (see tasks/done/stop-agent-from-the-thread/reviews/).

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation

- What changed: in `tests/ui/test_0011_0056_stop_agent_from_the_thread.py` `ACTIVE_AGENT_JS` and `HEADER_HEIGHT_JS` moved up beside `SLOW_FAILURE_MS`, so all constants sit above `slow_failure`, which now has two blank lines around it. Test file only; no template change, no version bump.
- Tests: the UI file passes (32 passed). Backend suite and `tach check` ok.
- Screenshots: none (no UI change). Mutation check: not applicable (no new behaviour).
- Open questions: none. Limits: other constants added by earlier tasks in the same file stay next to the tests that use them.

## Review
- Rounds: 2 (batch listener-stop-ux). Round 1: feature APPROVED, code APPROVED, UI CHANGES REQUESTED (hint false positive: padding made scrollHeight 100 against clientHeight 96 at 375 px with 3-4 agents). Rework 8f2981b measures the last child bottom against the list client box. Round 2: feature, code and UI all APPROVED.
- Findings: No findings. Round 2 code review confirmed all new constants sit in the top block of the test file.
- Outcome: approved.
- Reports in `tasks/done/listener-stop-ux/reviews/`, screenshots in `tasks/done/listener-stop-ux/` (`screenshots-ui1/`, `screenshots-ui2/`) and `tasks/done/group-constants-above-slow-failure-helper-in-stop-agent-test/screenshots/`.
