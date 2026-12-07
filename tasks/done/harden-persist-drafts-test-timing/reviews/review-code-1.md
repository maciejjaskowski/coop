# Code review 1: harden-persist-drafts-test-timing (commit 678687a)

Checked against `agents/REVIEW_CODE.md`.

- Comments in code: none in the diff. Names are clear (`wait_for_stored_draft`, `wait_for_held_request`, `HOLD_POLL_MS`). OK.
- Magic constants: `HOLD_POLL_MS`, `CLOCK_START_MS`, `CLOCK_PAUSE_MS` are named module constants, matching the existing test convention (`WAIT_MS`). One residual literal: `CLOCK_PAUSE_MS = CLOCK_START_MS + 1000`. Name it (for example `CLOCK_PAUSE_OFFSET_MS`) so it is clear it must stay below the debounce. The old `SAVE_WAIT_MS` constant is removed from this file (it correctly stays in test_0052's own file). The `.js` string in `wait_for_stored_draft` has no literals.
- `agents/coop-api.md` in sync: yes, no product change.
- `agents/architecture.md` implementation flags in sync: yes, no product change.
- Test file names vs ADR numbers: `test_0017_persist_drafts.py` is unchanged. Frontmatter lists ADR 0052 while the commit says `adr: none`; fix one of them.
- Unused change: `slug` is now read in `test_draft_typed_after_failed_send_is_restored_beside_the_bubble`; fine.

Verdict: APPROVED
