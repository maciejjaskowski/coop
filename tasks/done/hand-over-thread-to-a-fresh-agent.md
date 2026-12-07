---
ui_principle: [Clean slate]
adr: [0011, 0036, 0041, 0044, 0056]
findings: [B-06]
severity: medium
---

# Hand the thread over to a fresh agent

## Problem
The user cannot start a fresh **Agent** for a **Thread** from the thread page. Nothing produces a hand-over for the new agent: the old agent is stopped at once, and what it knows is lost unless the **Pinned note** (shared note) is current.

## Evidence
- B-06: tasks/review_ui/screenshots/b-listeners-thread-1440.png

## Acceptance criteria
- [ ] A "start fresh agent" button shows a copyable onboarding command for this **Thread**.
- [ ] A "hand over" action appends a **Control line** that asks the old agent to refresh the shared note (as a proposal, ADR 0041) before it is stopped.
- [ ] The thread page shows when the hand-over is done (the old agent has answered the request) or has timed out.
- [ ] The old **Listener** is stopped only after the user has accepted the proposed note, or has chosen to skip it.
- [ ] A fresh agent receives the shared note, the active agent instructions and all section content and replies through the API.

## Test plan
- Backend: the hand-over request is a **Control line** in `comments.jsonl` (append-only, earlier lines unchanged); the done mark is derived from the agent's reply to it.
- UI suite: Playwright copies the onboarding command, starts a hand-over with a fake agent, accepts the proposed note, and sees the old listener removed.
- Fake the agent; no LLM call.

## Notes
- Third task of three (split of `agent-control-from-the-ui`). Needs `stop-agent-from-the-thread` and `edit-agent-instructions-in-the-ui` done, and ADR 0056 accepted.
- Needs the amendment of ADR 0011 recorded in ADR 0056 (start action next to clear).

## Implementation
What changed (ADR 0056):
- Backend `src/interactive_docs/hand_over.py`: `POST /api/hand-over` appends a `hand_over_request` Control line (append-only; reuses an open pending request); `POST /api/hand-over/answer` appends a `hand_over_answer` line (the agent's reply); `GET /api/onboarding?doc=` returns the copyable onboarding command; `GET /api/state` adds `hand_over {id, agent_id, requested_ts, status}` derived from comments.jsonl and the clock (pending, done, timed_out), absent after a `stop_listening` line for that agent. Timeout 300 s lives in `config.yaml` `hand_over.timeout_seconds` and one constant `storage.HAND_OVER_TIMEOUT_SECONDS`.
- Template v106 (was v101 when implemented; renumbered at merge): `#hand-over` controls (start fresh agent with copy, hand over per listener, status, review proposed note, skip-and-stop / stop). The old listener is cleared only by the owner's click, through the existing `POST /api/listeners/clear`, after the note is accepted (Save in the proposal box) or skipped. A silent listener offers only skip-and-stop. en and pl catalog keys `handover.*`.
- Docs: agents/coop-api.md, agents/ui-inventory.md, agents/architecture.md (config section), CONTEXT.md (Hand-over), tach.toml.

Tests: `tests/test_0056_hand_over_to_a_fresh_agent.py` (10, backend), `tests/ui/test_0056_hand_over_thread_to_a_fresh_agent.py` (8: copy command, full hand-over with fake agent and accepted note, skip, timed out, en and pl at 375 and 1440 with overflow and 44 px checks). Full backend, scripts and bridges suites pass; neighbouring UI files (0036/0041, 0054) pass. Screenshots in `tasks/review/hand-over-thread-to-a-fresh-agent/screenshots/`.

Open questions and limits:
- The "active agent instructions" endpoint comes from `edit-agent-instructions-in-the-ui` (not merged here). The onboarding command names `/api/instructions` and `/api/agents.md`; add the instructions endpoint to it after that task merges.
- Hand-over is not enforced server-side: the stop is an owner click on the existing clear endpoint. No owner marker (ADR 0057) is applied to the new browser endpoint.
- The pi-rpc bridge ignores `hand_over_request` (no `section_id`), so a pi agent shows timed out after 5 minutes; the owner can then stop it without a note.
- The Stop button of `stop-agent-from-the-thread` may duplicate `[data-hand-over-stop]`; the merge agent should align them.
- Template version 101 was renumbered to 106 at merge (v101 to v105 taken by upgrade).

### Rework round 1 (combined: code C1-C4, UI 1-9)
- Code: removed the two JS comments, the hand_over.py module docstring, the model docstrings and the template trailing space; `not x` instead of `not bool(x)`. `HAND_OVER_COPIED_MS` stays a named constant in the template, like POLL_MS and SEARCH_DEBOUNCE_MS (template constants exception). REQUEST_TEXT stays English: it is for the agent.
- UI 1: `.hand-over-control` is 44 px high up to 768 px (`@media (max-width: 768px)`, `--touch-target-phone`), 24 px above.
- UI 2: "Copied" goes to its own `#copy-status` live region; the button label no longer changes.
- UI 3: timed out shows "Hand over again from X" and "Stop X" (no "note" wording).
- UI 4: stopping while pending needs a second click ("Stop X now? Click again to confirm", disarms after 5 s).
- UI 5: `#hand-over-help` line and a paste hint in the onboarding box.
- UI 6: onboarding textarea grows to the full command; selection cleared after Copy.
- UI 7: pending, done and timed out have icon, left border and tint, with text kept.
- UI 8: other listeners keep their buttons during a hand-over (start, or stop while another is pending, or silent stop).
- UI 9: both shared note proposal banners use catalog keys (en, pl).
- Tests: 9 new UI tests in `tests/ui/test_0056_hand_over_thread_to_a_fresh_agent.py` (17 pass, includes 768 px touch targets, two listeners, pl banner). Backend 455, scripts 111, bridges 91 pass.
- Template version was 101 at implementation; the merge renumbered it to 106.

## Review
- Rounds: 2 (feature 2, UI 2, code 2). Final verdicts: feature APPROVED r2 (dd3d3c6), UI APPROVED r2 (dd3d3c6), code r2 CHANGES REQUESTED (one must, docs only), fixed in 3eebcb9. No code review round 3 report exists for 3eebcb9.
- Round 1: code CHANGES REQUESTED (two template comments, hand_over.py docstring, trailing space, `not bool(x)`); UI CHANGES REQUESTED (9 findings: 26 px targets at 768, "Copied" not announced, timed-out wording and no retry, unconfirmed stop while pending, no help text, clipped command, no state cue, other listeners lose controls, English proposal banner in pl); feature APPROVED. All fixed in dd3d3c6.
- Round 2: UI and feature APPROVED. Code: `agents/ui-inventory.md` "Hand-over controls" was stale after round 2 (must). Fixed in 3eebcb9.
- Outcome: approved. The merge renumbered the template version from 101 to 106 (v101 to v105 taken by upgrade) and resolved conflicts in `_template/doc.html`, `agents/coop-api.md` and `config.yaml` by keeping both sides. The shared note proposal banner now uses the upgrade keys `shared_note.proposed_update` and `shared_note.proposed_newer` (the task's `shared_note.proposal_banner*` keys are removed). `/api/instructions` in the onboarding command now exists (edit-agent-instructions-in-the-ui merged first).
- Accepted limits, filed as follow-ups (existing todo tasks: support-hand-over-request-in-bridges, cover-api-hand-over-but-not-answer-in-adr-0057, align-hand-over-stop-selector-with-stop-agent-button, fix-onboarding-base-url-behind-path-prefix-proxy): the armed confirm button has no danger colour; the armed label change is not announced in a live region; relative time shows "0h00" in the proposal banner (pre-existing).
- Reports in `tasks/done/hand-over-thread-to-a-fresh-agent/reviews/`, screenshots in `tasks/done/hand-over-thread-to-a-fresh-agent/`.
