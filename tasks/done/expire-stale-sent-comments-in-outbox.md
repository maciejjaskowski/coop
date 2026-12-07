---
ui_principle: Honest status
adr: [adr/0017-optimistic-client-side-echo.md]
findings: []
severity: medium
---

# Expire stale sent comments in the Outbox

## Problem
A comment with Send status `sent` stays in the Outbox (and in `localStorage`) until it lands in `state.json` (ADR 0017, template v66). If the comment never lands (for example the agent never reads it), it stays in the Outbox for ever, and the reader sees "sent, waiting to be read" without end.

## Acceptance criteria
- [ ] A `sent` Outbox entry has a time limit. After the limit, the UI shows the entry as stale, with a clear text and a way to retry or discard it. Decide the limit and write it in ADR 0017 (amendment).
- [ ] The entry keeps its text. Nothing is lost silently, and the entry is not posted a second time without the user action.
- [ ] An entry that lands before the limit is removed as before. No comment shows twice.
- [ ] After a reload the stale state is kept (the send time is stored with the entry).
- [ ] `agents/ui-inventory.md` (Send status section) describes the stale state.

## Test plan
- UI test: seed a `sent` entry older than the limit; the stale state shows, also after reload. Retry and discard work. An entry younger than the limit shows as `sent`.
- Screenshots at 375 and 1440.

## Notes
- Follow-up of `verify-sent-comments-rendered-after-reload`, open question "A `sent` entry that the agent never lands stays in the Outbox without a time limit".

## Implementation
- `config.yaml` `outbox.sent_stale_after_ms: 900000` (required field of `OutboxConfig`; env override `INTERACTIVE_DOCS_OUTBOX_SENT_STALE_AFTER_MS` works as for the other keys).
- `_template/doc.html` (v72): the Outbox entry stores `sentAt` when the POST returns ok. `isStaleSent()` shows the entry as `data-send-status="stale"` with text "sent, but not read by the agent yet", "retry" and "discard". A timer re-renders when the limit passes. Retry re-POSTs under the same id (idempotent); discard removes the entry and persists. Entries stored before this change use `ts` as the send time.
- ADR 0017 amendment (still Proposed) records the limit; `agents/ui-inventory.md` Send status section updated.
- Tests: `tests/ui/test_0017_stale_sent_comment.py` (stale shows, survives reload, nothing posted, fresh stays `sent`, retry once, discard after reload, `sentAt` stored). Updated `tests/test_0017_comment_idempotent_client_id.py` for the new config key. Backend: 349 passed. Related UI files (offline outbox, sent reload, sensitive mode) pass.
- Screenshots: `screenshots/before-fresh-sent-{375,1440}.png`, `screenshots/after-stale-{375,1440}.png`.
- Open question for the owner: is 15 minutes the right limit? In sensitive mode (memory only) the stale state does not survive reload, as the Outbox does not.
- Known limitation: the stale state is per browser; the limit counts from the last successful POST.

### Rework round 1
- Config key renamed to `outbox.sent_stale_after_ms` (900000); the template has no `MS_PER_SECOND` or margin constant. `stale` added to CONTEXT.md Send status.
- retry and discard are bordered buttons on their own row (min 44x44 at <= 768 px, min 24x24 above, `gap-3`), full opacity (the stale bubble drops `opacity-70`), dark red text, explicit `focus-visible` outline. The label sits on its own line, so "yet" no longer wraps alone.
- New tests: retry when the comment is already stored under the entry id (one line, one bubble after landing); lands before the limit shown once; touch-target sizes at 375 and 1440; label not dimmed.
- Screenshots at 375, 768 and 1440 replace the old ones. Backend 349 passed; UI files run one at a time pass (one CDN `Page.goto` timeout in the sensitive-mode file, retried green).

## Review
Round 1 (commit faab2cf): feature CHANGES REQUESTED, code CHANGES REQUESTED, UI CHANGES REQUESTED. Rework in `ffefbc5`.
Round 2 (commit ffefbc5): feature APPROVED, code APPROVED, UI CHANGES REQUESTED for one point only: non-blocking per orchestrator, 768 px threshold, owner decision pending. At exactly 768 px the retry and discard buttons are 24 px high instead of 44, because `max-md` stops below 768 px while the rule says up to 768 px. The UI report is not an approval. Same treatment as `raise-tag-button-touch-target`. Reports in `tasks/done/expire-stale-sent-comments-in-outbox/reviews/`.
Evidence: `tests/ui/test_0017_stale_sent_comment.py` 11 passed; backend 349 passed (reviewers); UI review at 375, 768 and 1440 with screenshots in `tasks/done/expire-stale-sent-comments-in-outbox/screenshots/`.
Merge: template renumbered v72 -> v81 (upgrade was at v80), changelog oldest first; `agents/ui-inventory.md` says "template v81" for the stale `sent` state. The planned `i18n-language-switcher` merge (v81) did not happen in this batch, so v81 is the next free number.
Open owner question: new config key `outbox.sent_stale_after_ms` = 900000 ms (15 minutes). Is 15 minutes right?
Non-blocking nit: `CONTEXT.md` comma.
