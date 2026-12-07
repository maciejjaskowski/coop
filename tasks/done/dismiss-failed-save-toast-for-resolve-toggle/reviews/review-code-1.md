# Code review 1: dismiss-failed-save-toast-for-resolve-toggle (commit 8d52485)

Checked against agents/REVIEW_CODE.md.

1. No magic constants: `RESOLVE_SAVE_ERROR_VISIBLE_MS` (8000) is a named JS constant in `_template/doc.html`, not in `config.yaml`. Verdict: NOT a blocking violation. Precedent in the same template: POLL_MS (2500), NOTES_POLL_MS (15000), METRICS_POLL_MS, TASKS_POLL_MS, TOC_CLOCK_MS, SEARCH_DEBOUNCE_MS (200), SEARCH_HIGHLIGHT_MS (3000) are all named JS constants. Only `outbox.*` and `drafts.*` timings are in `config.yaml` and injected (`{{OUTBOX_CONFIG}}`, `{{DRAFTS_CONFIG}}`); they affect delivery and storage. Pure display timings stay in the template. The change follows the dominant precedent, and the glyph is named too (`RESOLVE_SAVE_ERROR_DISMISS_GLYPH`). The rule text ("use config.yaml with env override") is still not met in the strict sense. Proposed follow-up, not for this task: one task that moves all display timings of the template into a `ui:` block in `config.yaml` with env override.
2. Test does not pin the 8 s value (must fix). `test_failed_save_message_goes_away_by_itself...` reads the constant with `page.evaluate("RESOLVE_SAVE_ERROR_VISIBLE_MS")` and runs the clock for that long. Mutation on a `git archive` copy: constant changed to 800000000, all 18 tests still pass. The test cannot fail for a wrong value. Fix: use a named test constant (8000) and assert the toast is present just before and gone just after.
3. Catalog keys: `resolve.saveError.dismiss` exists in both `en` ("Dismiss") and `pl` ("Zamknij"). Good. But no test reads the pl label or the catalog lookup. Mutation: `aria-label` hardcoded to "Dismiss" instead of `t(...)`: all 28 tests (test_0053 dismiss + test_0054) still pass. Add a test with language pl that asserts "Zamknij".
4. `textContent` is used for the message and the glyph (ADR 0051). `replaceChildren()` clears. Good.
5. Comments in code: none added to JS. The template version header text follows the existing convention.
6. `setResolveSaveError` clears the timer on each call, so a repeated failure restarts it (verified). `setSectionResolved` calls `clearResolveSaveError()` directly. Check whether the `if (!message) return;` branch is still reachable; remove it if not.
7. Test file name `test_0053_failed_save_toast_dismiss.py` matches ADR 0053. `agents/coop-api.md` and `agents/architecture.md`: no API or flag change, in sync. `agents/ui-inventory.md` updated.
8. Mutations caught: removing the click handler (6 failures), removing the 768 px media rule (2 failures). Mutations that survived: findings 2 and 3.

CHANGES REQUESTED
