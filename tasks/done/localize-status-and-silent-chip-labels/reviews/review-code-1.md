# Code review 1: localize-status-and-silent-chip-labels

Verdict: APPROVED

Scope: only `tests/ui/test_0054_status_and_silent_chip_labels.py` (14 tests) and the screenshots. There is no template or backend change, so `agents/coop-api.md` and the architecture flags do not change.

1. The test file has no code comments. It has a one-line module docstring, as `test_0054_language_switcher.py` does.
2. The file name matches ADR 0054, and every test name ends in `_adr_0054`. All tests use the `ui` marker via `pytestmark`. All selectors are literal.
3. No magic values. The constants are named, and the labels come from the en and pl dicts in the test.
4. All 14 tests pass (57 s).
5. Mutation check on `git archive 5b15a69` under `$TMPDIR/mut.XXXXXX`, each mutant run twice. All five were killed:
   - M1: header chip hardcoded to "Finished" (killed).
   - M2: pl `implementation.queued` reverted to "Queued" (killed).
   - M3: pl `agent.silent_badge` reverted (killed).
   - M4: contents-panel chip hardcoded to "Queued" (killed).
   - M5: en `agent.silent_for` hardcoded as a literal in `silentText` (killed).
6. Non-blocking: `test_chip_screenshots_adr_0054` makes no assertion. Its name could say it only captures screenshots.
7. Non-blocking: nothing covers the `not_started` chip or the non-silent `in_progress` chip.
