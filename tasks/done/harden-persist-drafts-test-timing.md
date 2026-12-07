---
ui_principle: Test quality
adr: []
findings: []
severity: low
---

# Make the persist-drafts in-flight test deterministic and bounded

## Problem
`test_text_typed_while_send_is_in_flight_survives_reload` in `tests/ui/test_0017_persist_drafts.py` catches the regression only if delivery ends inside the 300 ms debounce window. With slow delivery the test passes on the old code (false pass). Its `while not held: page.wait_for_timeout(20)` loop has no bound, so a failure hangs the suite.

## Evidence
- Feature review 2 of `persist-drafts-across-reload`, nits A and B.

## Acceptance criteria
- [x] The test controls time (`page.clock`, or a larger `INTERACTIVE_DOCS_DRAFTS_SAVE_DEBOUNCE_MS` for this test) so the result does not depend on delivery speed.
- [x] The wait for the held request uses `page.expect_request` or a bounded loop with a clear failure message.
- [x] With the old `discardDraftIfSent` the test fails every time.

## Test plan
- Run the test 20 times; it passes each time. Revert the rework fix locally; it fails each time.

## Notes
- Test-only change; no ADR (frontmatter adr corrected to empty at merge).

## Implementation
- Changed only `tests/ui/test_0017_persist_drafts.py`.
- Race: five tests slept `save_debounce_ms + 200` and then read localStorage or reloaded; on a slow machine the debounced write had not landed. Each sleep is now `wait_for_stored_draft`, which waits (bounded by `WAIT_MS`) until the stored draft equals the typed text.
- In-flight test: `page.clock.install` plus `pause_at` freezes the debounce timer, so delivery speed no longer decides the result. `wait_for_held_request` is bounded and fails with a clear message instead of hanging.
- Before: 10 runs of the file, 16 passed in all 10 (the flake did not reproduce here; it depends on load).
- After: 10 runs, 16 passed in all 10.
- Mutation: with `discardDraftIfSent` forced to always clear the timer, the in-flight test failed 5 of 5 runs. The mutation was reverted.


## Review
Round 1 (commit 678687a): feature APPROVED, code APPROVED, UI N/A (test-only). Reports in `tasks/done/harden-persist-drafts-test-timing/reviews/`.
Evidence: `tests/ui/test_0017_persist_drafts.py` 16 passed in 5 reviewer runs and 10 implementer runs (the test plan asked for 20; 10 were run); mutation of `discardDraftIfSent` fails the in-flight test 5 of 5.
Merge: frontmatter `adr: [0052]` corrected to `adr: []` (notes and commit say no ADR). Acceptance boxes ticked.
Non-blocking notes: name `CLOCK_PAUSE_MS = CLOCK_START_MS + 1000` (follow-up `name-clock-pause-offset-in-persist-drafts-test`); `wait_for_stored_draft` has low mutation sensitivity (only the Send test needs it); `test_0052_sensitive_mode_memory_only.py` still uses `SAVE_WAIT_MS` sleeps.
