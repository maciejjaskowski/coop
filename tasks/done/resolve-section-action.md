---
ui_principle: Compression
adr: [adr/0053-resolve-section-action.md]
findings: [B-02]
severity: low
---

# Resolve and Unresolve a section (owner action; "Hide outdated" hides Resolved sections)

## Problem
"Hide outdated" collapses sections by a heuristic (`implementation_status == finished` or tag `done`, no unread reply). The product owner decided on 2026-12-06: option B. The owner marks a section Resolved by an explicit action, and the mark is stored in `state.json`. The heuristic goes away.

## Decision (product owner, 2026-12-06)
- Option B: an explicit owner "Resolve" action per section, stored in `state.json`.
- Not chosen: A (heuristic, was implemented), C (age-based).

## Acceptance criteria
- [ ] Each top-level section has a Resolve button and, when Resolved, an Unresolve button (owner only).
- [ ] The state is stored in `state.json` per section (a boolean plus the time; exact field is set in ADR 0053).
- [ ] An API endpoint sets and clears it. It follows the id addressing of ADR 0010.
- [ ] "Hide outdated" collapses exactly the Resolved sections. The `OUTDATED_IMPLEMENTATION_STATUS` and `OUTDATED_TAGS` constants and their use in `_template/doc.html` are removed.
- [ ] General, Artifacts and the shared note can never be Resolved and are never hidden.
- [ ] CONTEXT.md term "Resolved section" is used in the UI text, the tooltip, `agents/prd.md` 4.2.11, `agents/ui-inventory.md` (line about `OUTDATED_*`) and `agents/coop-api.md`. The CONTEXT.md term "Outdated section" is replaced by "Resolved section".
- [x] ADR 0053 is accepted by the human (2026-12-06).
- [ ] The agent cannot Resolve (the endpoint is for the owner; see ADR 0053 for the check).
- [ ] An agent reply in a Resolved section reopens it: `resolved` becomes false and the section shows the updated dot (owner decision 1A, 2026-12-06).
- [ ] An agent reply in General or Artifacts shows the updated dot (as now). These sections never reopen (owner decision 2A, 2026-12-06).

## Test plan
- Backend: set and clear the flag; unknown section id returns 404; General, Artifacts and shared note are rejected with 400; the flag survives a reload of `state.json`; the flag is in `GET /api/state`; a new agent reply in a Resolved section clears it and sets the updated dot; a reply in General or Artifacts sets the dot only.
- UI: click Resolve, section shows Resolved; "Hide outdated" collapses it; Unresolve and the section is shown again; the state survives a page reload; General and Artifacts have no Resolve button; a section with `finished` status and no Resolve is not hidden (the old heuristic is gone).
- Check by grep that no `OUTDATED_*` constant is left in the template.

## Owner decisions (2026-12-06, answered by the owner: "1A, 2A")
Mapping used, from the order of the questions and the recommendation. The owner can correct it.
- 1A: an agent reply in a Resolved section clears Resolved (reopens) and shows the updated dot.
- 2A: General and Artifacts show the updated dot on an agent reply.
Nothing is blocked. The implementer needs no further answer from the owner.

## Notes
- Was `decide-outdated-section-rule`. See `tasks/done/collapse-controls-and-persisted-state/reviews/review-feature-1.md`.

## Implementation
What changed (ADR 0053, template v70):
- `state.json` sections get optional `resolved` (bool) and `resolved_ts`. `PUT /api/section/resolved {doc, section_id, resolved}` sets and clears them (one atomic write, `version` +1). General, Artifacts and `notatka-wspolna` answer 400; an unknown doc or section id, or a nested item id, answers 404; a body with `agent_id` answers 403.
- `POST /api/reply` with `text` reopens the Resolved top-level section that holds the target (also for an item or tab reply), in the same write as the reply. The existing updated dot then shows on a collapsed section. A status-only reply does not reopen. General and Artifacts only get the reply.
- Template: `resolveControlHtml()` puts a Resolve or Unresolve button and a "Resolved" chip in the section summary. "Hide outdated" calls `resolvedSectionIds()`. `OUTDATED_*` constants and `isOutdatedSection()` and the old "skip a section with an updated dot" rule are removed (grep finds no `OUTDATED_` left in the template).
- Constants `GENERAL_SECTION_ID`, `ARTIFACTS_SECTION_ID`, `UNRESOLVABLE_SECTION_IDS` live in `storage.py` (`routes_docs.py` uses them).
- Docs: CONTEXT.md, `agents/prd.md` 4.2.11, `agents/ui-inventory.md`, `agents/coop-api.md`. Template version 70 with changelog entry.

Tests (new fail without the fix: 2 backend fail without the reopen line, 6 of 7 UI fail on the old template):
- `tests/test_0053_resolve_section_action.py` (18): set/clear, version +1, in `GET /api/state`, 404/400/403 cases, nested item, reopen on reply (also nested, same write, status-only does not reopen), General/Artifacts reply.
- `tests/ui/test_0053_resolve_section_action.py` (7): Resolve and Unresolve, Hide outdated collapses exactly Resolved, reload keeps state, no button on General/Artifacts/shared note, finished status alone hides nothing, reply reopens a collapsed Resolved section with the updated dot, button size 24 px desktop and 44 px at 375.
- `tests/ui/test_collapse_controls_and_persisted_state.py`: the two tests of the old heuristic are removed (33 pass).
- Full backend suite: 339 passed, 1 skipped.
- Manual: throwaway hub on port 18953, Chrome, screenshots below (looked at 1440 and 375). At 375 the 44 px button wraps to its own line under the title.

Screenshots in `tasks/done/resolve-section-action/screenshots/`: `1440-1-before.png`, `1440-2-resolved.png`, `1440-3-hidden.png`, `375-1-before.png`, `375-2-resolved.png`, `375-3-hidden.png`.

Known limitations / open questions:
- The 403 check uses `agent_id` in the body as the agent marker, the same marker the metrics use. An agent that omits `agent_id` is not refused (the hub has no auth, ADR 0008). Follow-up task `harden-owner-only-endpoints`.
- The button label "Hide outdated" is kept (CONTEXT.md term); the tooltip says "Collapse the Resolved sections".

## Rework 1
- Reopen test now monkeypatches `now_iso` (fails without the reopen). Docstrings removed; `reopen_resolved_section` renamed `reopen_resolved_section_on_agent_reply`.
- 403 marker note added to `agents/coop-api.md` and ADR 0053; `agents/architecture.md` says Implemented.
- The reserved-id 400 is answered before the doc lookup (noted in `agents/coop-api.md`; kept on purpose, no doc read needed).
- `setSectionResolved` reverts the optimistic state when the save fails.
- UI F1: focus returns to the same section's `button.resolve-toggle` after the re-render. F2: `title` and `aria-label` with "Resolved section" on the button and the chip. F3: `.resolve-toggle:focus-visible` outline, checked with real Tab presses.
- UI F4: kept the 44 px target at 375; the row still wraps under the title (about 100 px collapsed). Not compacted.

## Review
Round 1: feature reviewer APPROVED, code reviewer CHANGES REQUESTED (3 small items), UI reviewer CHANGES REQUESTED. Rework 1 (see above). Round 2: code reviewer APPROVED, UI reviewer APPROVED. Reports in `tasks/done/resolve-section-action/reviews/`; screenshots in `tasks/done/resolve-section-action/screenshots/`.
- Template version: v70 (renumbered at merge; the branch had v66, upgrade was at v69).
Non-blocking notes:
- When the save of a Resolve toggle fails, the optimistic state is reverted but the user sees no message. Follow-up: `show-failed-save-message-for-resolve-toggle`.
- `resolvedSectionIds()` style nit: a loop over one-element tuples in the code; left as is.
