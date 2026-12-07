---
ui_principle: No surprises
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
---

# Avoid a stopped listener reappearing for one poll

## Problem
A /api/state response that was in flight when the clear landed carries the old list, so the stopped agent shows again with an enabled button until the next poll (2.5 s). A second click appends a second stop_listening line (feature review 1 finding 3, accepted limit).

## Evidence
- [ ] A stopped agent stays hidden until a state response newer than the clear arrives; UI test with a delayed state response.

## Acceptance criteria
- Finding from the stop-agent-from-the-thread review (see tasks/done/stop-agent-from-the-thread/reviews/).

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation

- What changed: `poll()` numbers each state request (`stateRequestSequence`). On a 2xx clear `stopListener()` stores the current number for that agent (`stoppedListenerSequences`). `dropStoppedListeners()` removes the agent from `state.listeners` of every response whose request number is not newer, so a response that was in flight when the clear landed cannot bring the stopped agent back (no enabled button, no second `stop_listening` line). A response requested after the clear is trusted and clears the memory, so an agent that registers again shows at the next poll. Template version 126 with history entry; `agents/ui-inventory.md` section 18 note.
- Tests: `tests/ui/test_0011_0056_stop_agent_from_the_thread.py` (32 passed): a state response held across the stop and released afterwards (real response body fetched before the clear) leaves the agent hidden and the log with one control line; an agent that registers again after a stop shows within a poll. Backend `pytest -q -p no:tach --ignore=tests/ui` and `tach check` ok. Mutation (removed the `dropStoppedListeners` call): the stale-response test fails.
- Screenshots: none, the change has no visual effect.
- Open questions: the thread-bar stop control and the header buttons share this path (`stopListener`), so both benefit. The home page (`index.html`) has its own x and is not changed.
- Limits: only `state.listeners` is filtered; other parts of a stale state (for example hand-over status) are not.

## Review
- Rounds: 2 (batch listener-stop-ux). Round 1: feature APPROVED, code APPROVED, UI CHANGES REQUESTED (hint false positive: padding made scrollHeight 100 against clientHeight 96 at 375 px with 3-4 agents). Rework 8f2981b measures the last child bottom against the list client box. Round 2: feature, code and UI all APPROVED.
- Findings: Low: the hand-over stop (`stopHandOverAgent`) does not use the stale-response guard, so an older slow poll can show a stopped agent once (follow-up, P2); a reordered older response can also re-show the agent once, because any newer response deletes the memory entry.
- Outcome: approved. Template v119 renumbered to v126 at merge.
- Reports in `tasks/done/listener-stop-ux/reviews/`, screenshots in `tasks/done/listener-stop-ux/` (`screenshots-ui1/`, `screenshots-ui2/`) and `tasks/done/avoid-stopped-listener-reappearing-for-one-poll/screenshots/`.
