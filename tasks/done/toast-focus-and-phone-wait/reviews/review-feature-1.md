# Feature review 1: toast-focus-and-phone-wait

Verdict: APPROVED

## focus-and-escape-for-failed-save-toast (40f85d4)
- AC1 focus to Resolve toggle after dismiss: met (`dismissResolveSaveError()`; section id passed from `setSectionResolved`). Optional chaining covers a vanished section.
- AC2 Escape dismisses: met (document keydown, only when the toast has content).
- AC3 catalog key with title placeholder, en and pl: already present (`resolve.save_failed`, lines 1344 and 1597); a new pl test guards it. Claim confirmed.
- AC4 timer stops on hover or focus: met (mouseenter/focusin stop; mouseleave/focusout restart for the full time unless `:hover, :focus-within`). Text span got `pointer-events-auto`, so the whole message counts as hovered.
- Mutants, run by me twice each on a tiny copy (36/36 baseline green): Escape disabled -> 3 failed; hover hold disabled -> 3 failed; focus move replaced by blur -> 6 failed. All killed both times.
- Escape, hold and focus tests run in en only; pl is covered only for the text.

Findings (non-blocking):
1. Low: a new failed-save message that arrives while the old one is hovered or focused starts the timer at once (`setResolveSaveError` calls `startResolveSaveErrorTimer()`), and mouseenter does not fire again. The hold is lost for that message. Rare edge.
2. Low: Escape handler does not check `event.defaultPrevented` or the target. Escape in a text field while the toast shows dismisses the toast and moves focus to the toggle. Other Escape handlers still run. Acceptable, but note it.
3. Low: the stop-failed message has no section, so focus stays (implementer open question). Fine to leave.
4. Low (process): `tasks/prioritized.csv` is stale after the two todo files moved (`scripts/test_gen_prioritized_csv.py` 2 tests fail). Merge step regenerates it (`python scripts/gen_prioritized_csv.py`).

## wait-for-visible-left-pane-width-after-reopen-in-phone-width-test (1d0fecc)
- AC1 `wait_for_selector(state="visible")` then `wait_for_function` width > 0: met. AC2 `getAnimations` wait and constant removed: met. AC3 5 runs in a row: claimed by implementer, not re-run by me; a flake cannot be proven fixed by runs.
- Playwright "visible" already needs a non-empty box, so the second wait is close to redundant. The task text asks for it.

Tests I ran: backend `--ignore=tests/ui` 657 passed; `tach check` OK; scripts 170 passed, 2 failed (finding 4).
