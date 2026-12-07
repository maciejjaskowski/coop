---
ui_principle: Compression
adr: []
findings: [B-02]
severity: medium
---

# Collapse controls and persisted collapse state

## Problem
Each section collapses with one click, but there is no collapse-all, no way to hide old (resolved or outdated) sections, and the collapse state did not survive a reload in the review test. A new reply also re-opens a collapsed section. The user cannot keep the page small and focused on what is current. PRD 4.2.11 already promises that collapsed state is remembered between visits, so this is also a defect.

## Evidence
- B-02: tasks/review_ui/screenshots/b-collapse-two-1440.png, tasks/review_ui/screenshots/b-reopen-on-update-1440.png

## Acceptance criteria
- [ ] "Collapse all" and "Expand all" controls exist; each is one click.
- [ ] A "hide outdated" control hides sections that are resolved or archived-like (define the rule with the product owner).
- [ ] Collapse state of every section survives a reload (as PRD 4.2.11 says).
- [ ] The state is keyed by section id, and a change of unrelated content does not reset it (hash only stable content).
- [ ] A new reply marks the section as updated (unread dot) but does not re-open it, unless the user set "auto-open on new reply".
- [ ] Individual replies can be folded.

## Test plan
- UI suite: Playwright collapses two sections, reloads, asserts they stay collapsed; sends a new agent reply (fake) and asserts the section stays collapsed with an unread dot.
- UI suite: collapse-all then expand-all.

## Notes
- Decision for the product owner: what makes a section "outdated" (a resolve action, an age, or an agent flag)? There is no resolve state for sections today.
- If a new section status is added to state.json, an ADR is needed.
- Pre-existing, seen again in the UI reviews of wave 2 (`persist-drafts-across-reload`, `sticky-thread-header-and-toc-scroll-spy`): a manually collapsed normal section opens again after a reload, because `applyCollapse` compares a render-time hash with the stored hash. Default sections (General, Artifacts) were fixed in `sticky-thread-header-and-toc-scroll-spy`; the same fix (hash only real content) must cover normal sections.

## Implementation
- Template version 58 (`_template/doc.html`). No ADR: collapse state stays in `localStorage`, no `state.json` or API change.
- Root cause of the reopen bug: the stored hash was taken from live DOM `innerHTML` at toggle time and compared with the render-time hash, so any DOM noise reopened the section. Now the stored state always wins, and `seen` holds `data-content-key` (hash of the section's html, reply ids, items, tabs only). Stored shape: `{collapsed, seen}`; old entries without `seen` count as seen.
- Controls (`#collapse-controls`, inside `#new-section-panel`): Collapse all, Expand all, Hide outdated, "Auto-open on new reply" checkbox (`coop.collapse.autoOpenOnReply`). Collapse all and Expand all save all sections in one write.
- A new agent reply on a collapsed section shows a dot (`.collapse-updated-dot`) and keeps it collapsed; opening clears the dot; the checkbox opens it instead.
- Reply fold: Fold/Unfold button per saved comment/reply, kept in `interactive-doc-reply-fold:<slug>`.
- Open decision for the product owner: "outdated" is implemented as `implementation_status == finished` or tag `done`, with no unread reply, never General/Artifacts/shared note (`OUTDATED_*` constants). "Hide outdated" collapses these sections; it does not remove them from the page.
- Docs: `agents/prd.md` 4.2.11, `agents/ui-inventory.md` 4.1/4.3/12.1.
- Tests: `tests/ui/test_collapse_controls_and_persisted_state.py` (10 tests). Whole UI suite passes file by file; backend `283 passed, 1 skipped`.
- Screenshots: `tasks/review/collapse-controls-and-persisted-state/screenshots/` at 1440, 1280, 768, 375 (expanded, collapsed after reload, updated dot, collapse all, keyboard focus).

## Review

Merge commit: c3c2c50 (no ADR; template version 58).

| Round | Feature | Code | UI |
|---|---|---|---|
| 1 (38c2073) | Changes requested (6 items) | Changes requested (9 items) | Changes requested (2 defects) |
| 2 (7f0d3bc) | Approved | Approved | Approved |

Rework: Collapse all keeps `seen` (the updated dot survives Collapse all and reload); shape validation for `loadCollapseState()` and `foldedReplyIds()` (corrupt storage no longer hides sections); tests for tag `done`, finished with unread reply, General/Artifacts exclusion, corrupt storage (21 parametrized); a ToC click with everything collapsed names the clicked section; named constants in tests, no fixed sleeps; dot colour in CSS variable `--updated-dot-color`; CONTEXT.md terms (Updated dot, Outdated section, Fold (a reply), Auto-open on new reply); `agents/ui-inventory.md` 4.3 and 12.1 fixed.

Reports (`reviews/`): [feature 1](collapse-controls-and-persisted-state/reviews/review-feature-1.md), [code 1](collapse-controls-and-persisted-state/reviews/review-code-1.md), [UI 1](collapse-controls-and-persisted-state/reviews/review-ui-1.md), [all 2 (feature + code + UI)](collapse-controls-and-persisted-state/reviews/review-all-2.md). Reviewer screenshots: `collapse-controls-and-persisted-state/reviews/ui1`, `ui2` (scripts not kept).

### Follow-ups

- Product-owner decision: what is an outdated section? A (implemented, recommended): `finished` status or tag `done`; B: a Resolve action stored in state.json (needs an ADR); C: age-based. Also confirm that General/Artifacts show a dot instead of reopening on an agent reply (todo: `decide-outdated-section-rule`).
- Tab walk flagged add-column-left/right and "Looks good" buttons at 375 px as covered by the sticky bars; not investigated (todo: `investigate-covered-controls-in-tab-walk`).
- Unfixed risk: a click at the same instant as a poll re-render can lose a toggle (todo: `fix-lost-toggle-on-poll-rerender`).
- Optional nits: reflow the long line in `agents/prd.md` 4.2.11; `hasUpdatedDot` reads the rendered DOM; the hide-outdated test uses page internals (`lastState`, `unreadReplyIds`) and writes state.json directly; the ToC highlight can stay on a requested section after a scrollbar drag until it leaves the view.
