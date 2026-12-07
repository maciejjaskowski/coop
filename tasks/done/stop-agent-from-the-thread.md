---
ui_principle: [Experimentation, Clean slate]
adr: [0011, 0049, 0056]
findings: [B-06]
severity: medium
---

# Stop an agent from the thread

## Problem
The user can stop a **Listener** only from the home page (the x next to its name). The thread page lists no listeners and has no stop control. To get a clean slate for one **Thread**, the user must leave it.

## Evidence
- B-06: tasks/review_ui/screenshots/b-listeners-thread-1440.png, tasks/review_ui/screenshots/b-home-listeners-1440.png

## Acceptance criteria
- [ ] The thread page shows the **Listeners** of this **Thread**, with the **Agent state** or **Silent agent** mark of each.
- [ ] Each listener has a stop button. It has the same effect as the home x (ADR 0011): the listener is removed and a `stop_listening` **Control line** is appended.
- [ ] After a stop, the thread page shows that no agent watches the **Thread**.
- [ ] The stop button asks for no confirmation text but cannot be pressed twice by mistake (disabled until the call ends).

## Test plan
- Backend (ADR 0011 tests): clear-listener still removes one entry and appends `stop_listening`; no new endpoint is needed.
- UI suite: Playwright stops a listener from the thread page; the list updates on the next **Poll**.
- Fake the agent; no LLM call.

## Notes
- Depends on ADR 0056 only for the shared wording. The first task of three (split of `agent-control-from-the-ui`); the other two are `edit-agent-instructions-in-the-ui` and `hand-over-thread-to-a-fresh-agent`.

## Implementation
What changed
- `_template/doc.html` (template version 104): `#doc-listeners` is now the **Listener** list of the **Thread**. `renderListeners()` draws each `.doc-listener` mark (agent id, grey `silent for N min` for a **Silent agent**) and a sibling `button.stop-listener`. `stopListener()` posts the existing `POST /api/listeners/clear` (ADR 0011) and keeps the button disabled until the call ends. With no **Listener** the line says "no agent watches this thread". New catalog keys `listeners.none`, `listeners.stop`, `listeners.silent`, `listeners.silent_for` in en and pl (silent text is now translated). Button is at least 44 px at 768 px and below; has a visible focus ring. Agent ids are set with `textContent` and `dataset`.
- No backend change, no new endpoint. The listener line and silent text moved from `text-slate-400` to `text-slate-500` (contrast above 4.5:1); `tests/ui/test_0049_agent_liveness.py` now asserts `text-slate-500`.
- Rework round 1: the list is updated in place by agent id (no `replaceChildren`), so keyboard focus survives polls, joins and stops (focus moves to the next stop button or the search box after a stop). `stopListener` removes the entry only on a 2xx answer and handles a rejected fetch. `#doc-listeners` has a fixed min-height and a capped, scrollable max-height (24/44 px per row). Reverted the unrelated `max-md` -> `max-[768px]` change on collapse/expand/hide-outdated. Compact target uses `--touch-target-compact`; x button has `title`; gap 8 px for the focus ring; stale v38 comment amended. Merge of `upgrade`: already up to date, version stays 101 (renumber at merge).
- Rework round 2: `stopListener` records whether the stop button had focus before it disables it; after a stop focus moves to another stop button (or the search box), after a failed stop it returns to the same button (no more loss to BODY). The result is announced in a hidden `#listener-status` (`role="status"`), catalog keys `listeners.stopped` and `listeners.stop_failed` (en, pl). Review nits: mark is built with class `doc-listener` (no fallback), `catch {` without binding, poll wait in the focus test is named (`POLL_INTERVAL_MS`, `POLLS_TO_WAIT`). Skipped: capped-list hint (UI nit 2).
- Rework round 3: the two focus-loop tests wait `FRAMES_TO_SETTLE` animation frames before reading `document.activeElement` (Chrome blurs a disabled button one frame late). Mutation check on a `git archive` copy (focus restore on failure removed): the failed-stop test now fails; on HEAD focus and announcement tests passed 5 runs in a row. Added a Polish test for the status announcement (21 tests).
- Rework round 4: the focus-loop tests settle by time (`FOCUS_SETTLE_MS` = 300) instead of frames, and the failed-stop test answers slowly (`SLOW_FAILURE_MS`) so the button stays disabled across frames, as Chrome then blurs it (a fast answer made the mutation pass by chance). Mutation (focus restore on failure removed, `git archive` copy): 5 of 5 runs fail with focus on BODY; HEAD passed 3 runs in a row.
- Docs: `agents/ui-inventory.md` section 18, `agents/coop-api.md` (`stop_listening`).

Tests
- New `tests/ui/test_0011_0056_stop_agent_from_the_thread.py` (21 tests; round 2 added looped (5x) focus after stop with others remaining, looped focus after failed stop, status announcement; round 1 added focus after poll, focus after join, failed clear, stable height): list and buttons, stop removes entry and appends one `stop_listening` line, empty state, disabled while call runs, silent mark kept, hostile agent id, no overflow plus 44 px target at 375/768/1440, focus ring, en and pl labels. Fake agent, no LLM call.
- Passing: that file, test_0049, test_0054_message_catalog, test_0054_static_chrome_strings, test_0054_language_switcher, test_0051_group_and_agent_id_in_doc_list, test_tab_walk_controls_not_covered_by_sticky_bars. Backend 445 passed, `scripts` 111, `scripts/bridges` 91. Existing `tests/test_listener_asymmetry.py` (ADR 0011) already covers the clear endpoint.
- Screenshots: `tasks/review/stop-agent-from-the-thread/screenshots/` (en and pl, 375 and 1440, with agents and with none).

Open questions
- The stop button is available to anyone who can open the page; ADR 0057 (owner marker, Proposed) would restrict it later.
- "Agent state" per listener is only the silent mark; the per-comment state of ADR 0049 stays on comments.

Limits
- The poll can show a stopped agent again for one cycle if a poll response was already in flight; the next poll corrects it.
- The `x` glyph is the same as on the home page; no confirmation by design.

## Review
- Rounds: 5 (feature 2, UI 3, code 5). Final verdicts: feature APPROVED r2, UI APPROVED r3, code APPROVED r5 (rework commit 4f694f9).
- Round 1 (CHANGES REQUESTED): keyboard focus lost on every poll (list rebuilt with `replaceChildren`); `stopListener` ignored the response; header height jumped; many long ids filled the phone viewport; silent text not localized; stale v38 history comment; unrelated `max-[768px]` change. All fixed (in-place keyed update, removal only on 2xx, fixed min height and capped scroll, `listeners.*` catalog keys, comment amended, change reverted).
- Round 2: focus lost to BODY after a stop while others remain (race with the disabled button). Fixed with `moveFocusAwayFrom` and `hadFocus`; result announced in `#listener-status` (`role="status"`).
- Rounds 3-5 (tests only): the failed-stop focus test did not detect a removed focus restore. Fixed with `FOCUS_SETTLE_MS` and a slow failure helper; mutation fails 5 of 5 runs.
- Outcome: approved. Merge renumbered the template version from 101 to 104 and moved the silent text to the shared `agent.silent*` catalog keys of upgrade (`listeners.silent` and `listeners.silent_for` removed; the listener mark uses `listeners.silent_item`).
- Accepted limits, filed as follow-ups: no hint that more listeners exist when the list is capped; no message after a failed clear; the listener line is not in the sticky thread bar; a stopped agent can reappear for one poll; Space activation after a failed stop can show BODY focus in a standalone harness; nit on `slow_failure` placement in the UI test.
- Reports in `tasks/done/stop-agent-from-the-thread/reviews/`, screenshots in `tasks/done/stop-agent-from-the-thread/`.
