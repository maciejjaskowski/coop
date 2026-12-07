# Feature review 1: fix-duplicate-text-after-reload-with-pending-outbox (HEAD bc1ba2d)

Verdict: APPROVED (one out-of-scope finding, F1, to file as its own task)

## Checks run
- Backend `.venv/bin/python -m pytest -q -p no:tach`: 308 passed, 1 skipped.
- UI (`-m ui`, one file at a time): test_0017_persist_drafts 16 passed; test_0017_offline_outbox 2 passed.
- Without the fix (guard line removed in a temp edit, restored with git checkout): `test_failed_send_then_reload_shows_text_once_in_bubble_then_clears_both` FAILS (`'first draft text' == ''`); 15 others pass. The new `test_draft_typed_after_failed_send_is_restored_beside_the_bubble` passes both with and without the fix. That is expected: it guards against an over-broad fix, not the bug.
- Live, real Chrome, throwaway hub 8297 (sensitive off), route to /api/comment aborted:
  - Failed send of "  same text  \n" then reload: box empty, 1 failed bubble, no console errors. Trim works.
  - Same text left as a Draft in section Beta (never sent): still restored in Beta after reload. The guard is per section.
  - Typed "other text" in Alpha after the failed send, reload: box "other text" and 1 failed bubble. Both restored.
  - Route unblocked: bubble auto-retried and reached `sent`. Draft "other text" is still restored after reload (correct, it was never sent).
- Hub 8161 not touched. Hubs 8297/8298 stopped by PID.

## Findings (ranked)
F1 (medium, out of scope, pre-existing): Sensitive mode does not make Drafts/Outbox memory-only. ADR 0052 says they stay in memory while INTERACTIVE_DOCS_SENSITIVE is on (default on). Live on hub 8298 (sensitive on) text was written to localStorage (`interactive-docs-draft:*`, `interactive-docs-outbox:*`) and restored after reload. In `_template/doc.html`, `SENSITIVE_MODE` is used only for the badge; `writeStoredJson` ignores it. Same on master. This change does not cause it, and the fix behaves the same in both modes. File a separate task. ADR header already says "Implemented", which is wrong.
F2 (low, note): The acceptance criterion "retry from the bubble" has no button in the UI. Retry is automatic with backoff and works after reload (seen live). Nothing in this change affects it. No copy-text action exists either.
F3 (low, accepted limitation): Before reload, the failed text also stays in the box (box clears only on success). I judge this acceptable. It is visible to the user and a deliberate edit, and the criterion targets the post-reload duplicate. A later task may clear the box on Send and restore it on failure.
F4 (info): Once the entry is sent, the stored Draft is cleared by existing `discardDraftIfSent` (covered by the unit-level UI test). In my live run the Draft for Alpha was a different text, so it stayed, as it should. Guard suppresses a draft only while an unsent entry has equal trimmed text, so editing the box back to the entry text hides it after reload (documented, intended).

## Verdict
APPROVED. Acceptance criteria 1 and 3 are met and tested; criterion 2 (retry) works through the auto-retry. Docs (ADR 0052, CONTEXT.md, ui-inventory) and template version bump (v62) are in place.
