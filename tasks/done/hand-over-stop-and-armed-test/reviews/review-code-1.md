# Code review 1: hand-over-stop-and-armed-test

Verdict: CHANGES REQUESTED (minor, tidy only)

Checked against `agents/REVIEW_CODE.md`, `agents/dev-practices.md`, `agents/TESTING.md`.

Pass:
- No new code comments except template history (v127 entry added; header says 127 and equals the highest history entry).
- No new magic constants in the template; test constants (`SETTLE_AFTER_STALE_MS`, `HELD_WAIT_MS`) are named. `STOP_ANY` removed.
- No new `t()` calls.
- Test names carry the ADR number (`test_adr_0056_...`); files unchanged in name.
- `agents/ui-inventory.md` has the v127 note.
- Backend 651 passed, tach OK, both UI files pass (39 and 24).
- Mutations confirmed (see feature review).

Findings:
1. `stopHandOverAgent` repeats the POST fetch (method, headers, JSON body) in one long line, duplicating `postHandOverJson`. Let `postHandOverJson` return the response (or take an `onOk` step) and write `const response = await postHandOverJson(...)`-style code once; keep `remember` call conditioned on `response.ok`. Also `await poll()` is then in one place.
2. Tidy: the two new tests in `test_0011_0056_stop_agent_from_the_thread.py` sit before the `hand_over_stop()` helper they use (defined near line 458). Valid Python, but move the helper above its first use.
3. Follow-up task (not blocking): poll chains multiply when `poll()` is called from actions (see feature review finding 1).
