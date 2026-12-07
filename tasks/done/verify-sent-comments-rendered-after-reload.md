---
ui_principle: No lost content
adr: [0017]
findings: []
severity: medium
---

# Sent comments are not re-rendered after a reload (verify on base first)

## Problem
The UI reviewer of `persist-drafts-across-reload` saw a comment that was sent and delivered missing from the thread after a reload. It is not known whether this is a regression of the Drafts work or a defect that exists on `master`. The related wave 1 follow-up: a comment that reached the server but is not landed disappears after reload (ADR 0017).

## Evidence
- `tasks/done/persist-drafts-across-reload/reviews/review-ui-1.md` and `review-ui-2.md`.

## Acceptance criteria
- [ ] First reproduce on the base commit (before `persist-drafts-across-reload`); record the result in this file.
- [ ] If the defect is pre-existing, a sent comment shows in the thread after a reload, or the Outbox still shows it as pending until the agent lands it.
- [ ] A comment never disappears and is never shown twice.

## Test plan
- UI suite: send a comment, reload at once, assert exactly one bubble with the right Send status.

## Notes
- Verify before fixing. Related: `offline-outbox-and-honest-send-status` follow-up about comments that reached the server but are not landed.

## Implementation

### Reproduction on the base
The defect exists before `persist-drafts-across-reload`. Test `test_sent_not_landed_comment_is_shown_once_with_sent_status_after_reload` fails on commit `ff172b9~1`: after the hub accepts a comment (Send status `sent`) and the page reloads, no bubble shows. Cause: `persistOutbox()` stored only entries that are not `sent` (introduced by `offline-outbox-and-honest-send-status`), so a `sent` comment that is not yet in `state.json` was lost on reload.

### What changed
- `_template/doc.html` (version 62): `persistOutbox()` stores every pending comment with its status (`sent` or `failed`). `restoreOutbox()` restores `sent` entries as `sent`; they are not posted again (`retryAllUnsent()` retries only entries that are not `sent`). `purgeConfirmedPending()` removes an entry once its id is in `state.json`, and `commentBlock()` hides a pending entry whose id is already confirmed, so no comment shows twice.
- `adr/0017-optimistic-client-side-echo.md`: amendment text states that a `sent` comment stays in the outbox until it lands (status of the amendment unchanged, Proposed).
- `agents/ui-inventory.md`: same rule in the Send status section.
- New test `tests/ui/test_0017_sent_comment_survives_reload.py` (3 tests): one bubble with status `sent` after reload; after a second reload still one bubble and one line in `comments.jsonl`; after the agent lands the comment, one confirmed bubble, no `sent` label, also after another reload.

### Tests run
- New file: 3 passed (all 3 failed before the fix).
- `tests/ui/test_0017_offline_outbox.py`: 2 passed. `tests/ui/test_0017_persist_drafts.py`: 15 passed (one run showed 1 setup error, not reproduced on re-run). `tests/ui/test_0017_sent_comment_rendering.py`: 3 passed.
- Backend: 308 passed, 1 skipped.
- Manual: throwaway hub on port 8437, Chrome, 375 and 1440 widths: send, wait for "sent, waiting to be read", reload, one amber-free `sent` bubble remains. Screenshots in `tasks/done/verify-sent-comments-rendered-after-reload/screenshots/`.

### Open questions and limits
- A `sent` entry that the agent never lands stays in the Outbox (and in `localStorage`) without a time limit, as the ADR already states for the in-memory echo.
- Sensitive mode (Outbox in memory only) is still not implemented; with it on, a reload loses a `sent` comment again. That is a separate task.
- Text shown twice after reload with an undelivered Outbox entry (box Draft plus failed bubble) is not part of this task.

## Review
Round 1: feature reviewer APPROVED, code reviewer APPROVED (minor notes), UI reviewer APPROVED (375, 768, 1440). Reports in `tasks/done/verify-sent-comments-rendered-after-reload/reviews/`; UI screenshots in `tasks/done/verify-sent-comments-rendered-after-reload/screenshots/`.
- Template version: v66 (renumbered at merge; upgrade was at v65). The Outbox now uses `readContentJson`/`writeContentJson`, so in sensitive mode a `sent` entry is kept in memory only (lost on reload, as for other Outbox entries).
- At merge the new UI test file got the `sensitive_mode_off` fixture (sensitive mode is on by default after v62).
