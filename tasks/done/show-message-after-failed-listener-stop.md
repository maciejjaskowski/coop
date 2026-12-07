---
ui_principle: No lost communication
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
---

# Show a message after a failed listener stop

## Problem
After a failed POST /api/listeners/clear from the thread page the stop button only re-enables. Screen readers hear the status region, sighted users see nothing (feature review 2 finding 1).

## Evidence
- [ ] A visible message (toast or inline) appears after a 500 or network error; UI test in en and pl.

## Acceptance criteria
- Finding from the stop-agent-from-the-thread review (see tasks/done/stop-agent-from-the-thread/reviews/).

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation

- What changed: `stopListener()` in `_template/doc.html` now also calls `setResolveSaveError(t("listeners.stop_failed", { agent }))` when the clear call fails (non-2xx or network error). The existing dismissable `#resolve-save-error` message (auto-hides after 8 s, 44 px dismiss at <=768 px) shows it, next to the existing `#listener-status` live region. No new catalog key (`listeners.stop_failed` exists in en and pl). Template version 124 with history entry; `agents/ui-inventory.md` section 18 note.
- Tests: `tests/ui/test_0011_0056_stop_agent_from_the_thread.py` (25 passed, 3 new + parametrised: 500 and network abort in en, 500 in pl, no message after a successful stop). Backend `pytest -q -p no:tach --ignore=tests/ui` 616 passed; `tach check` ok. Mutation (removed the new line in a copy): the 3 failure tests fail.
- Screenshots: `screenshots/failed-stop-375-en.png`, `failed-stop-1440-pl.png`.
- Open questions: the toast element and function keep the name "resolve save error"; a rename to a generic toast name was left out to keep the change small.
- Limits: when several listeners fail in one "stop all", the toast shows only the last failure (each also goes to the status region).

## Review
- Rounds: 2 (batch listener-stop-ux). Round 1: feature APPROVED, code APPROVED, UI CHANGES REQUESTED (hint false positive: padding made scrollHeight 100 against clientHeight 96 at 375 px with 3-4 agents). Rework 8f2981b measures the last child bottom against the list client box. Round 2: feature, code and UI all APPROVED.
- Findings: Low: the toast reuses `#resolve-save-error` and `setResolveSaveError`, so the name no longer fits (follow-up, P3); with several failures in stop-all the toast shows only the last one (the status region keeps all); Polish message wraps inside the agent id at 375 px (follow-up, P3); the toast covers lower controls at 375 px for up to 8 s (follow-up, P3); the same text in the status region and the toast may be announced twice (unverified).
- Outcome: approved. Template v117 renumbered to v124 at merge.
- Reports in `tasks/done/listener-stop-ux/reviews/`, screenshots in `tasks/done/listener-stop-ux/` (`screenshots-ui1/`, `screenshots-ui2/`) and `tasks/done/show-message-after-failed-listener-stop/screenshots/`.
