---
ui_principle: No ghosting
adr: [0011, 0033, 0012, 0028]
findings: [C-12, C-11]
severity: high
---

# Agent liveness and per-comment working status

## Problem
A dead agent looks the same as a live one. The listener stays in the list forever, and the "in progress" and "awaiting input" marks never expire. Three days after the agent died, the page still said it was listening. The user also cannot see whether an agent is working on one particular comment. The user may wait for an agent that is gone.

## Evidence
- C-12: tasks/review_ui/screenshots/c-ghost-dead-3days-1440.png, tasks/review_ui/screenshots/c-ghost-index-dead-3days-1440.png
- C-11: tasks/review_ui/screenshots/c-ghost-alive-1440.png, tasks/review_ui/screenshots/c-ghost-index-alive-1440.png

## Acceptance criteria
- [ ] An agent can send a heartbeat (new endpoint, for example POST /api/heartbeat with doc and agent_id). The server stores the last-seen time per listener.
- [ ] If no heartbeat arrives for a timeout (default 2 minutes, configurable through the config object, no direct env reads), the listener is shown grey with "silent for N min", on the thread page and on the home page.
- [ ] "In progress" marks of a silent agent change to "agent silent for N min" and are not shown as active work.
- [ ] Each comment shows a state: received, working, answered. The state comes from agent events, not from guessing.
- [ ] A listener that comes back (new heartbeat) turns live again with no manual action.
- [ ] The server never removes a listener by itself (ADR 0011 rule stays: only the browser clears).

## Test plan
- Backend (named after ADR 0011): heartbeat updates last-seen; listener is reported stale after the timeout using a fake clock (no sleeping); the listener entry is never removed by timeout.
- Backend: per-comment state transitions received -> working -> answered through the reply endpoint (ADR 0028). Fake the agent.
- UI suite: Playwright with a fake clock, asserts the grey state on the thread page and the home page.

## Notes
- ADR 0011 says "no automatic timeout or liveness check". Amend it (or add a new ADR) to add a heartbeat; the add-only/clear-only split can stay as is.
- SKILL.md must tell the agent to send heartbeats (ADR 0012 watcher loop is the natural place). A pi-rpc bridge (ADR 0044) must send them for its agent.
- Decision for the product owner: timeout length, and whether a silent agent should also raise the awaiting-input mark (ADR 0033).

## Implementation
- Proposed ADR [0049](../../adr/0049-agent-heartbeat-and-per-comment-state.md) (Status: Proposed) amends ADR 0011; index in agents/architecture.md; 0011 carries a pointer note only. Renumbered from 0048 after merging `upgrade` (0048 is the section html rewrite ADR).
- Backend: `POST /api/heartbeat` (400 missing fields, 404 unknown listener, never re-adds); `/api/listen` also sets `last_seen`; listeners carry `silent` and `silent_seconds`; `GET /api/state` and `GET /api/docs` carry `agent_silent_seconds` (set when every listener is silent). Comment `agent_state` (received/working/answered) set by `/api/comment/land` and `/api/reply` (`comment_id`, `comment_state`), forward-only.
- Settings: new `liveness:` section in `config.yaml` (`silence_timeout_seconds` 120), loaded by `_load_section` into `LivenessConfig`; env `INTERACTIVE_DOCS_LIVENESS_<KEY>`; the older `INTERACTIVE_DOCS_AGENT_SILENCE_TIMEOUT` still works. The bridge keeps its own `PI_BRIDGE_HEARTBEAT_INTERVAL` (separate process).
- UI: _template/doc.html (version 52) and index.html show grey "silent for N min" listeners, "agent silent for N min" instead of in-progress marks, and Agent state labels next to (not instead of) the Send status. CONTEXT.md terms: Agent state, Silent agent.
- Decisions for the product owner: timeout 120 s; heartbeat every 30 s; a silent agent does NOT raise awaiting-input (open alternative in ADR 0049); silence is doc-wide (all listeners silent), not per mark; heartbeat for a cleared listener returns 404.
- Tests: tests/test_listener_heartbeat.py, tests/test_comment_agent_state.py (fake clock), bridge tests, and browser tests tests/ui/test_0049_agent_liveness.py (Agent state sequence, silent agent and revival on the thread page, silent agent on the home page).
- Screenshots: tasks/review/agent-liveness-and-per-comment-status/ (after-*). Before: tasks/review_ui/screenshots/c-ghost-*.
- Bridge: `HubClient.reply` takes `comment_id` and `comment_state`. The daemon sends `working` before the Pi call and `comment_id` on the final reply, so `agent_state` reaches working, then answered. Heartbeat interval is a bridge setting only (one constant in `scripts/bridges/config.py`).
- Not done: nothing known.

## Review

- Feature reviewer: approved.
- Code reviewer: approved.
- UI reviewer: approved.
- Merge commit: 5162267.

### Follow-ups

- The grey "silent" text has nearly the same colour as "listening".
- `_write_lock` and `_read_listeners` are used as private names across modules (about 30 sites). See new task `rename-private-storage-names`.
