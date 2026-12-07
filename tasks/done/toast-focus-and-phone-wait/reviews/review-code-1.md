# Code review 1: toast-focus-and-phone-wait

Verdict: APPROVED

Checked against agents/REVIEW_CODE.md and agents/dev-practices.md.

- Comments in code: none added. Only new prose is the template history block (v127; renumber to v129 at merge is expected). History lines are within 100 columns.
- Magic constants: `RESOLVE_SAVE_ERROR_HOLD_SELECTOR`, `HOLD_LONGER_THAN_AUTO_DISMISS_MS`, `POLISH_FAILED_SAVE_FRAGMENT`, `PANE_HAS_WIDTH_SCRIPT` are named. Timer still uses `UI_CONFIG.resolve_save_error_visible_ms`. OK.
- Docs: `agents/ui-inventory.md` has a v127 entry that matches the code. `agents/coop-api.md` and `agents/architecture.md` flags are untouched; no API or flag change. OK.
- Test names: 0053 file, names end in `_adr_0053`. The phone-width file has no ADR, as before. OK.
- t() keys: literal. Message set with `textContent`, so no XSS path.
- Naming follows existing names. The v92 history edit is accurate.

Findings (non-blocking):
1. Low: `PANE_HAS_WIDTH_SCRIPT` repeats the logic of `PANE_WIDTH_SCRIPT` (`getBoundingClientRect().width`). Nit.
2. Low: `clearResolveSaveError()` does not reset `resolveSaveErrorSectionId`; harmless, stale state after auto-dismiss.
3. Low: `tasks/prioritized.csv` stale (2 script tests fail); regenerate at merge.

Mutation checks: see feature review (3 mutants, each run twice, all killed). Temp copy deleted.
