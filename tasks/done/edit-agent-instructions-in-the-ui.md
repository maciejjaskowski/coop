---
ui_principle: [Experimentation]
adr: [0022, 0036, 0044, 0056]
findings: [B-05, B-07]
severity: medium
---

# Edit the agent instructions in the UI

## Problem
The user cannot change how the **Agent** behaves from inside the app. Only the **Pinned note** (shared note) and canned **Actions** exist. There is no editor for agent instructions, and the user cannot try two wordings and compare them.

## Evidence
- B-05: tasks/review_ui/screenshots/b-thread-top-1440.png
- B-07: no screenshot (finding text only)

## Acceptance criteria
- [ ] A per-**Thread** "agent instructions" editor exists (per-**Group**: see ADR 0056, open question).
- [ ] The user can save a variant (name, text, active flag) and compare two variants as a **Version diff**.
- [ ] Exactly one variant is active. The agent reads the active text through the API at the start and after each change.
- [ ] A change appends a **Control line** so a watching agent reads the new text.
- [ ] The pi-rpc bridge (ADR 0044) gives the active text to its agent in the same way.
- [ ] The hooks in scope are decided by the owner before work starts (see Notes).

## Test plan
- Backend: variants stored per **Doc** and returned by the new read endpoint; exactly one active; an invalid variant is dropped on read (ADR 0021 tolerance); the control line is appended once per change.
- Backend: `GET /api/instructions` (ADR 0022) is unchanged.
- UI suite: Playwright edits, saves, activates and diffs two variants.
- Fake the agent; no LLM call.

## Notes
- Hooks are open: the review means in-app configuration. Ask the owner which hooks (before reply, on comment, on stop) are in scope.
- Second task of three (split of `agent-control-from-the-ui`). Needs ADR 0056 accepted first.

## Implementation

What changed (ADR 0056, owner answers: per doc for now, any hooks, variant comparison is a Version diff only):
- Backend: new modules `agent_instructions.py` (storage in `<doc>/agent_instructions.json`, pydantic models, one-active rule, control line) and `routes_agent_instructions.py`. `GET /api/agent-instructions?doc=` returns `{variants, active, updated_ts, hook_events}`; `PUT` replaces the list. 400 on duplicate ids and on a non-empty list without exactly one active variant. An invalid stored variant is dropped on read (ADR 0021). A change that alters the stored list appends one `agent_instructions_changed` Control line; saving the same list appends nothing. `GET /api/instructions` is unchanged. `tach.toml` and the `app.py` wiring are updated.
- Hooks: each variant has an optional text per hook event (`before_reply`, `on_comment`, `on_stop`, the single list `HOOK_EVENTS`). Unknown events and empty texts are dropped.
- UI (`_template/doc.html`, template version 101): `#agent-instructions` toggle and panel under the toolbar. Variants list, editor (name, text, hooks), Make active, Delete, New variant, Save, and a compare area (two selects, `sharedNoteDiffHtml` diff over text plus hooks). DOM nodes and `textContent` only. `instructions.*` catalog keys in en and pl. Touch targets 44 px at 768 px and below; visible focus outline.
- pi-rpc bridge: `HubClient.agent_instructions()` and `PiBridgeDaemon._instructions_prefix()` put an `<agent_instructions>` block (text plus `<hook>` tags) before the next comment when the active variant differs from what that doc's pi process last received (also after a restart or crash); a removed variant sends one "removed" notice. A fetch failure is logged and the comment goes without the block.
- Docs: `agents/coop-api.md` (Agent instructions section, new control line), `SKILL.md` (step 5 note), `scripts/bridges/pi_skill_prompt.md`, `CONTEXT.md` (Agent instructions), `agents/ui-inventory.md` (18b), `app.py` docstring.

Tests:
- `tests/test_0056_agent_instructions_endpoint.py` (17): store, one active, invalid dropped, hooks, control line once per change, append-only, `/api/instructions` unchanged.
- `scripts/bridges/test_daemon.py` (4 new `test_0056_*`): first comment carries the block once, a change re-sends it, removal is announced, no block means verbatim text.
- `tests/ui/test_0056_agent_instructions_editor.py` (20): save, hooks, one active, diff, reload, delete, XSS, empty name, en and pl, no overflow at 375/768/1440, touch targets, focus outline, contrast >= 4.5:1.
- Full runs: backend 462 passed, `scripts` 115 passed, `scripts/bridges` 95 passed, `tach check` ok.
- Screenshots (en, pl at 375 and 1440): `tasks/review/edit-agent-instructions-in-the-ui/screenshots/`.

Open questions:
- Hooks are stored and delivered as text only. Nothing in the hub runs them; the agent applies them. Is that enough, or should a hook have an on/off flag?
- The bridge puts the block in front of the comment text, so a comment that is a pi slash command (for example `/clear`) right after a change reaches pi with the block before it.
- ADR 0057 (owner-only endpoints marker) is Proposed; `PUT /api/agent-instructions` does not use it yet and should when 0057 is accepted.

Limits:
- Per doc only (Q1). No cross-doc library of variants.
- The panel loads on open; an edit made in another tab shows after the panel is closed and opened again.
- The merge agent renumbers the template version if another task also took 101.

### Rework round 1 (code review 1, feature review 1)
- Size caps: `config.yaml` section `agent_instructions` (`max_variants` 20, `max_name_length` 100, `max_text_length` 20000, `max_hook_text_length` 5000), env override `INTERACTIVE_DOCS_AGENT_INSTRUCTIONS_<KEY>`, loaded by `storage.AgentInstructionsConfig`. `PutAgentInstructionsRequest` validates them; a breach answers 400 `{"error": ...}` and writes no control line. `GET` returns `limits`; the UI sets `maxlength` on name, text and hook fields and disables "New variant" at the variant limit. No new message text.
- Bridge: a comment starting with `/` goes to pi verbatim and the block waits for the next normal comment; the signature is stored only after `send` returns. `instructions_sent` renamed `instructions_signature_sent`.
- Renamed `save` to `save_and_report_change` (docstring removed); removed the unused `models` dependency in `tach.toml`; re-wrapped the `app.py` docstring; added **Hook** to `CONTEXT.md`.
- `agents/coop-api.md`: documents 404, doc 400, limit 400, and says browser-only is not enforced until ADR 0057 is accepted. Follow-up task for the 0057 marker is left to the orchestrator (the implementer does not edit `tasks/prioritized.csv`).
- New tests: 7 endpoint tests for the limits (`test_0056_*`), 2 bridge tests (slash command; block again after crash and restart), 3 UI tests (maxlength, New disabled at limit, hostile text and hook in the diff).
- Runs: backend 469 passed, `scripts` 117 passed, `scripts/bridges` 97 passed, `tach check` ok, UI file 23 passed.

### Rework round 2 (code review 2)
- Merged `upgrade`; template version was 104 then (v103 is taken by i18n-move-dynamic-strings); the final merge renumbered it to 105 (v104 is taken by stop-agent-from-the-thread). The `daemon.py` merge keeps `post_thinking` and the instructions prefix.
- `agents/ui-inventory.md` 18b now says the fields get `maxlength` from the GET `limits` and that `#instr-new` is disabled at `max_variants`.
- `maxlength` is set only when the limit is a number (`instructionLimitAttribute`). A hint `#instr-limit-hint` (`instructions.limit_reached`, en and pl) tells why "New variant" is disabled.
- New UI tests: hint shown at the limit, hint in Polish, no `maxlength` and "New variant" enabled when the hub sends no `limits`.
- Runs: backend 474 passed, `scripts` 138 passed, `scripts/bridges` 102 passed, UI file 25 passed (one run).

## Review
- Rounds: 3 (feature 2, UI 2, code 3). Final verdicts: feature APPROVED r2, UI APPROVED r2, code APPROVED r3 (commit 77634a2).
- Round 1 (code CHANGES REQUESTED, one MUST): no size cap on variant count, name, text and hook text in `PUT /api/agent-instructions`. Fixed with `config.yaml` section `agent_instructions`, 400 on a breach, `limits` in the GET answer and `maxlength` in the UI. Feature review 1 and UI review 1 were APPROVED; the Shoulds were the bridge slash command (`/clear` verbatim), the owner-request marker follow-up (ADR 0057, filed as apply-owner-request-marker-to-put-agent-instructions) and the `coop-api.md` error list.
- Round 2 (code CHANGES REQUESTED, should-level): `agents/ui-inventory.md` 18b did not describe the limits; `maxlength` guard when the hub sends no `limits`; no reason shown for the disabled "New variant" button. Fixed (`#instr-limit-hint`, `instructionLimitAttribute`). UI 2 and feature 2 APPROVED.
- Round 3: code APPROVED with one nit (blank line before `def _post_thinking` in `scripts/bridges/daemon.py`).
- Outcome: approved. The merge renumbered the template version from 104 to 105 (v104 is taken by stop-agent-from-the-thread). The `_template/doc.html` history comment keeps both v104 and v105 entries.
- Accepted limits, filed as follow-ups: blank line missing in `daemon.py`; `#instr-limit-hint` has no `role` or `aria-live` and the New variant button has no `aria-describedby`; the onboarding command does not mention `/api/instructions`. Open nits from earlier rounds (second-tab refresh, per-hook on/off flag) stay as they are.
- Reports in `tasks/done/edit-agent-instructions-in-the-ui/reviews/`, screenshots in `tasks/done/edit-agent-instructions-in-the-ui/`.
