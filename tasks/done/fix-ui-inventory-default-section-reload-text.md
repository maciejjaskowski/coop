---
ui_principle: Documentation
adr: []
findings: []
severity: low
---

# Fix ui-inventory text about default sections after reload

## Problem
`agents/ui-inventory.md` lines ~328-333 describe default sections (General, Artifacts). After the rework of `sticky-thread-header-and-toc-scroll-spy` they stay collapsed on reload while the stored state is collapsed, and any change (comment, reply, item, tab, Draft) opens them. The text does not say this.

## Evidence
- UI review 2 of `sticky-thread-header-and-toc-scroll-spy` (round 2 defect, fixed in code, not in the docs).

## Acceptance criteria
- [ ] `agents/ui-inventory.md` says that default sections stay collapsed on reload while the stored state is collapsed.
- [ ] It lists what opens them (any change, a Draft, the summary toggle, a ToC click).
- [ ] `agents/prd.md` 4.2.15 matches.

## Test plan
- Read-through only; no code change.

## Notes
- Doc-only task.

## Implementation
- Checked `_template/doc.html` `applyCollapse()`: a stored collapsed state wins; a change to a collapsed section only shows the updated dot, and opens it only with "Auto-open on new reply" on. So the task text "any change opens them" is wrong; the docs now state the real behaviour.
- `agents/ui-inventory.md` Defaults bullet: stays collapsed on reload while stored state is collapsed; lists what opens it (summary click, ToC click, Draft restore, change diff and search hit, Expand all, auto-open on reply).
- `agents/prd.md` 4.2.15 matches.
- Tests: read-through only, no code change.
- Open questions: none.


## Review
Round 1 (commit e57df43): feature, code CHANGES REQUESTED (docs said a comment shows the updated dot; PRD gave a closed list of four openers). UI N/A (docs only).
Rework (commit fbb6b6d): both defects fixed in `agents/ui-inventory.md` and `agents/prd.md` 4.2.15 (reply, item or tab shows the dot, not a comment; opener list no longer closed). Not re-reviewed by a second round: merged on the orchestrator's decision, docs only. Reports in `tasks/done/fix-ui-inventory-default-section-reload-text/reviews/`.
