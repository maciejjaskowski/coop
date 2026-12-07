---
ui_principle: Readability
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
priority: P2
---

# Announce the instruction limit hint and describe the New variant button

## Problem
`#instr-limit-hint` has no `role` or `aria-live`, so when the 20th variant is saved the hint appears without an announcement. The disabled "New variant" button has no `aria-describedby` that points to the hint. Found in UI review 2 of edit-agent-instructions-in-the-ui (nits 1 and 2).

## Acceptance criteria
- [ ] The hint is a status region (`role=status`) in en and pl.
- [ ] `#instr-new` has `aria-describedby="instr-limit-hint"` while the hint is shown.

## Test plan
- UI test in `tests/ui/test_0056_agent_instructions_editor.py` checks both attributes at the variant limit.

## Implementation
- `_template/doc.html` (v133): `#instr-limit-hint` has `role="status"` (named constant `INSTRUCTION_LIMIT_HINT_ID`). `#instr-new` gets `aria-describedby="instr-limit-hint"` only while it is disabled at the limit, so the id never points at a missing element. The history block and `agents/ui-inventory.md` (section for the instructions editor) describe it.
- Tests (`tests/ui/test_0056_agent_instructions_editor.py`, 32 passed): role and describedby in en and pl; no describedby below the limit; hint contrast >= 4.5 and no overflow at 375, 768, 1280 and 1440.
- Mutation checks (each twice, all failed as wanted): role removed; aria-describedby removed; aria-describedby set even below the limit; hint colour changed to slate-300.
- Open questions: a live region that is created with its text is not announced by every screen reader; the task asks for `role=status` on the new element, so no always-present region was added. Needs a human screen reader check.

## Review
- Round 1: feature review APPROVED, code review APPROVED, UI review APPROVED (screenshots in `tasks/done/ui-polish-and-i18n-sync/screenshots-ui1/`, en and pl at 375, 768, 1280, 1440, below and at the limit). Mutation checks all killed.
- Non-blocking notes became follow-ups: tidy tests (LIMIT_HINT constant, shared fill helper), 375 px slug notice, language switch inside the frame, screen reader check.
- Template version: the batch used v131; renumbered to v133 at merge (upgrade was at v132).
- Outcome: merged into upgrade. Reports: `tasks/done/ui-polish-and-i18n-sync/reviews/`.
