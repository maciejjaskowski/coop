---
ui_principle: No surprises
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
---

# Align [data-hand-over-stop] with the stop-agent button

## Problem
The hand-over stop control uses [data-hand-over-stop], while the stop-agent button uses another selector and label. The two controls look and read differently.

## Evidence
- [ ] Both controls share the data attribute naming, label and style, or the difference is stated in agents/ui-inventory.md.
- [ ] UI test for both controls at 375 and 1440 px.

## Acceptance criteria
- Finding from the hand-over review.

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation

- Decision: the evidence allows "share naming, label and style, or state the difference in agents/ui-inventory.md". The two controls serve different flows (the hand-over stop can need a two-click confirm and a note skip; the stop-agent x is the plain stop with failure feedback), so the selectors and labels stay separate and the difference is stated in `agents/ui-inventory.md` (hand-over section, "Two stop controls, one action"). No template change, no version bump.
- What is shared and now tested: both controls carry `data-agent`, name the agent in their label, post the same `POST /api/listeners/clear` body `{doc, agent_id}`, and reach the touch size (44 px at 375, 24 px at 1440).
- Tests: `tests/ui/test_0011_0056_stop_agent_from_the_thread.py` (34 passed) with the new test at 375 and 1440 px. Backend suite and `tach check` ok. Mutation (removed `data-agent` from the hand-over button): the new test fails at both widths.
- Screenshots: `screenshots/both-stop-controls-375.png`, `both-stop-controls-1440.png` (silent agents, both controls visible).
- Open questions: should the hand-over stop label read "Stop agent X" like the x? Left as is, since `handover.*` strings are asserted by other tests and ADR 0056 words them.
- Limits: the hand-over stop does not show the failed-stop message and does not feed the stale-poll guard of `avoid-stopped-listener-reappearing-for-one-poll` (it calls `poll()` after the clear, so only a response in flight at that moment could show the agent for one poll).

## Review
- Rounds: 2 (batch listener-stop-ux). Round 1: feature APPROVED, code APPROVED, UI CHANGES REQUESTED (hint false positive: padding made scrollHeight 100 against clientHeight 96 at 375 px with 3-4 agents). Rework 8f2981b measures the last child bottom against the list client box. Round 2: feature, code and UI all APPROVED.
- Findings: No findings. The difference between `[data-hand-over-stop]` and the stop-agent button is stated in `agents/ui-inventory.md` (the two-click flow), which the Evidence allows.
- Outcome: approved.
- Reports in `tasks/done/listener-stop-ux/reviews/`, screenshots in `tasks/done/listener-stop-ux/` (`screenshots-ui1/`, `screenshots-ui2/`) and `tasks/done/align-hand-over-stop-selector-with-stop-agent-button/screenshots/`.
