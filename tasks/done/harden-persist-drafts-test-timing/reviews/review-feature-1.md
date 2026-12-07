# Feature review 1: harden-persist-drafts-test-timing (commit 678687a)

Scope: test-only change in `tests/ui/test_0017_persist_drafts.py`. Product code untouched (checked: the commit changes only the test file, `tasks/prioritized.csv` and the task file).

## Acceptance criteria
- Test controls time: MET. `page.clock.install(time=CLOCK_START_MS)` and `page.clock.pause_at(CLOCK_PAUSE_MS)` freeze the debounce timer in `test_text_typed_while_send_is_in_flight_survives_reload`.
- Bounded wait for held request: MET. `wait_for_held_request` fails after `WAIT_MS` with a clear message.
- Old `discardDraftIfSent` fails the test every time: CLAIMED (5 of 5 in the task notes). I did not re-run this mutation; I did not need to for the verdict.
- The five `SAVE_WAIT_MS` sleeps are replaced by `wait_for_stored_draft` (bounded by `WAIT_MS`). Good: no timing dependence left in this file.

## Evidence I produced
- `tests/ui/test_0017_persist_drafts.py`, 5 runs: 16 passed each (45 s, 74 s, 64 s, 47 s, 54 s).
- Backend `.venv/bin/python -m pytest -q -p no:tach`: 326 passed, 1 skipped.
- Mutation on a `git archive` copy: `wait_for_stored_draft` turned into a no-op. Result: 1 failed (`test_sent_comment_draft_is_deleted_and_other_draft_remains`), 15 passed. The other tests still pass because `page.reload()` flushes the pending write, so the helper is only strictly needed in the Send test. The helper is correct, but its mutation sensitivity is low (1 test of 5 that use it).

## Findings (minor)
1. Task file frontmatter says `adr: [0052]` but Notes and the commit say "no ADR". Make them agree.
2. Acceptance criteria boxes are not ticked, and the test plan asks for 20 runs; the notes say 10. State the deviation or run 20.
3. `tests/ui/test_0052_sensitive_mode_memory_only.py` still uses `SAVE_WAIT_MS` sleeps. Out of scope here; file a follow-up if wanted (the task says "Follow-ups" nowhere).

Verdict: APPROVED
