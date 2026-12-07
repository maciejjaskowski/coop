---
ui_principle: Honest status
adr: [adr/0054-full-i18n-message-catalog.md]
findings: []
severity: medium
---

# Translate the Outbox labels to Polish

## Problem
The Outbox labels (sent, sending, not sent, will retry, retry now, copy text) are English only. Since a `sent` comment now stays sent until the agent reads it (task remove-sent-stale-time-limit), Polish users see English for as long as the agent is silent. Found by the UI and feature reviewers.

## Acceptance criteria
- [ ] Every Outbox label goes through MESSAGE_CATALOGS and shows in Polish with the pl locale.
- [ ] English text is unchanged.

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation
- Finding: the strings were already localized by ADR 0054 work (template v103: catalog keys `send_status.failed`, `retry_now`, `copy_text`, `sending`, `waiting`, en and pl, rendered through `tHtml`). No template or doc change, so no template version bump.
- Added only the missing tests to `tests/ui/test_0054_dynamic_strings.py`: pl `sending`, pl `sent` (waiting), en failed labels (not sent, retry now, copy text) unchanged, en `sent` unchanged. The existing test already covered the pl failed label and its two buttons.
- Tests: `test_0054_dynamic_strings.py` 26 passed; backend 501 passed, scripts 151, bridges 112, `tach check` OK. Mutation check (4 catalog mutants, each run twice): all caught.
- Screenshots (failed state, en and pl, 1440 and 375): `tasks/review/translate-outbox-labels-to-polish/screenshots/`.
- Open questions: none. Limitation: the `merge upgrade` step was a no-op (branch cut from current upgrade).

## Review
- Round 1: feature review APPROVED, code review APPROVED. Reports in `tasks/done/translate-outbox-labels-to-polish/reviews/`.
- Mutation check: 4 catalog mutants, all killed by the new tests.
- Claim verified: the Outbox strings were already localized (ADR 0054, template v103), so only tests were missing.
- UI review: N/A. The task adds tests and screenshots only. It does not change the template, so no UI change to review and no renumbering.
