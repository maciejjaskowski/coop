---
ui_principle: No lost content
adr: [0017, 0052]
findings: []
severity: medium
---

# No duplicate text after a reload with an unsent Outbox entry

## Problem
After a reload with an unsent (failed or pending) **Outbox** entry, the same text shows twice: in the restored comment box (**Draft**) and in the failed bubble. A second Send would send the comment twice. ADR 0052 records this as a known consequence.

## Evidence
- UI review of `persist-drafts-across-reload`: `ui-review-reload-pending-outbox-1280.png`, `ui-review2-failed-then-reload-1280.png` in `tasks/done/persist-drafts-across-reload/reviews/`.

## Acceptance criteria
- [ ] After a reload, text that is an Outbox entry is not also restored as a Draft in the comment box (or the Draft is removed when the Outbox entry is created).
- [ ] The user can still retry the entry from the bubble.
- [ ] A Draft typed after the failed send is still restored.

## Test plan
- UI suite: fail a send, reload, assert one bubble and an empty box; type new text, reload, assert both.
- Regression: draft survives the poll re-render (C-01).

## Notes
- Decide where the rule lives: a Draft is deleted when its text enters the Outbox, or restore skips equal text. Amend ADR 0052 either way.

## Implementation
- Rule: restore skips a stored Draft whose trimmed text equals an unsent Outbox entry of the same section (`isUnsentOutboxText()` in `restoreDrafts()`, `_template/doc.html`, template v65). The Draft stays stored until the hub confirms the comment, so the existing `discardDraftIfSent()` still cleans it.
- A Draft typed after the failed send differs from the entry, so it is restored. Retry from the bubble is unchanged.
- Docs: ADR 0052 Consequences amended (still Proposed amendment, not accepted), CONTEXT.md Draft, agents/ui-inventory.md Draft.
- Tests (`tests/ui/test_0017_persist_drafts.py`, ADR 0052): the failed-send-then-reload test now asserts an empty box and one bubble (it fails without the fix); new test for a Draft typed after the failed send. Regression C-01 (`test_draft_survives_poll_rerender_when_agent_reply_arrives`) passes.
- Screenshots: `tasks/review/fix-duplicate-text-after-reload-with-pending-outbox/screenshots/` (1440, 375).
- Known limitation: before any reload, the failed text also stays in the box (the box is cleared only on success). Out of scope.
- Open question: if the user edits the box text back to equal the entry text, it is hidden after reload. This is the intended rule.
