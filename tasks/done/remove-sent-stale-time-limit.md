---
ui_principle: Honest status
adr: [adr/0017-optimistic-client-side-echo.md]
findings: []
severity: low
---

# Remove the stale time limit for sent comments

## Problem
Since template v81 a `sent` outbox entry older than `outbox.sent_stale_after_ms` (15 minutes) turns `stale`: it shows "sent, but not read by the agent yet" with "retry" and "discard". The owner decided that a sent comment should stay `sent` until the agent reads it, however long that takes.

## Acceptance criteria
- [ ] An old `sent` entry (sentAt a year ago) shows "sent, waiting for the agent to read it" and no stale label.
- [ ] No "retry" or "discard" button appears for a `sent` entry (the comment is already stored on the hub, so no text can be lost).
- [ ] `outbox.sent_stale_after_ms` is gone from `config.yaml` and `OutboxConfig`; an old config file with the key is still loaded (key ignored).
- [ ] `sentAt` is no longer stored; an old stored entry that has it still loads as `sent`.
- [ ] `sending` and `failed` states, "retry now", "copy text" and backoff are unchanged.
- [ ] ADR 0017 has a new amendment marked Proposed; `agents/architecture.md`, `agents/ui-inventory.md` and `CONTEXT.md` are in sync.
- [ ] Template version bumped with a history entry.

## Test plan
- tests/ui/test_0017_sent_comment_has_no_time_limit.py: old entry stays sent, no stale label or actions, survives reload without posting, is removed when it lands, new entry stores no sentAt.
- tests/test_0017_comment_idempotent_client_id.py: config has no key, an old key is ignored, the page has no stale functions.
- Screenshots (en and pl, 375 and 1440 px) of an old sent entry.

## Implementation
- Template v101 removes the stale state (isStaleSent, sendStatusOf, scheduleStaleCheck, retryStaleSent, discardStaleSent, stale branch of pendingStatusHtml). `sentAt` is no longer stored; an old stored entry keeps the field and it is ignored. `sent_stale_after_ms` removed from config.yaml and OutboxConfig (pydantic ignores the key in an old config file).
- Decision: both "retry" and "discard" are removed for `sent` entries. The hub already stored the comment (POST returned ok), so retry is an idempotent no-op, and discard would only hide a stored comment from its author. No text can be lost, so no recovery action is needed. `failed` entries keep "retry now" and "copy text".
- ADR 0017 has a new amendment, Proposed only (the human accepts). architecture.md, ui-inventory.md and CONTEXT.md are in sync.
- Tests were written after the code. Check: copied to a `git archive HEAD` copy (old template), all 4 new UI tests fail there; on the new code they pass. Backend: 448 passed.
- Screenshots: screenshots/old-sent-{en,pl}-{375,1440}.png.
- UI review 1 rework: the sent label is now text-amber-800 and only a `sending` bubble keeps opacity-70, so the label passes 4.5:1 (new contrast test at 375 and 1440 px; it failed first only because the label wording differed, then was checked on the new code). Label reworded to "sent, waiting for the agent to read it". ADR bullet wrapped; the two config asserts merged. Screenshots retaken (en and pl, 375 and 1440). Not in this task (follow-ups): pl translation of Outbox labels, 44 px targets and focus ring of "retry now" / "copy text".

## Review
Round 1: feature APPROVED, code APPROVED, UI CHANGES REQUESTED (sent label contrast below 4.5:1, label wording, long ADR bullet). Round 2: feature, code and UI-2 all APPROVED. Reports in `tasks/done/remove-sent-stale-time-limit/reviews/`, screenshots in `tasks/done/remove-sent-stale-time-limit/screenshots/` and `reviews/screenshots-ui2/`.
Merge: `upgrade` already had template v101 (disable-gfm-strikethrough-in-rendered-markdown), so this task was renumbered to v102 (template header, `agents/ui-inventory.md`, history entry). One conflict, in the template history comment, resolved by keeping both entries. Backend 448 passed, scripts 116 passed, scripts/bridges 96 passed. UI: no_time_limit 6, offline_outbox 2, survives_reload 3, strikethrough_disabled 10 passed.
Non-blocking follow-ups filed in `tasks/todo/`:
- Translate the Outbox labels (sent, sending, not sent, will retry, retry now, copy text) to Polish.
- 44 px touch targets and focus ring for "retry now" and "copy text" in the Outbox.
- Wrap long lines (CONTEXT.md, ui-inventory bullet, ADR 0017 bullet, template history line).
- Test constant `PAGE_BACKGROUND_CHANNEL` is really the max channel value (255); rename or split.
