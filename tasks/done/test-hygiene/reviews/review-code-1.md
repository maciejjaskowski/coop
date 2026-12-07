# Code review 1: test-hygiene

Verdict: APPROVED

Checked against agents/REVIEW_CODE.md: no code comments added; no new magic constants (REGEX_SPECIAL_DIRECTORY_NAME, REFUSAL_TEXT, MAX_CHANNEL, SAVE_ERROR_TEXT, CHROME_DOC_TITLE are all named); agents/TESTING.md updated for the GNU sed note and consistent with the script; coop-api.md and architecture.md flags unaffected (no product change); test names keep ADR numbers; no private cross-module imports (tach check OK, pre-commit hook "no cross-module private use" passed).

Findings
1. (low, not blocking) scripts/test_ui_review_env.py: REFUSAL_TEXT = "UI runs already run" duplicates part of the script message in ui_review_env.sh; a wording change in the script breaks the test silently only for the negative assert (the positive test would also fail, so it is caught). Accept.
2. (low, not blocking) tests/ui/test_0017_sent_comment_has_no_time_limit.py: PAGE_BACKGROUND_CHANNEL = MAX_CHANNEL is an alias with the same value; acceptable (task allowed two constants).
3. (low, not blocking) tests/ui/test_0053...: SAVE_ERROR_TEXT depends on the `> span` structure of the toast; acceptable, covered by the test itself.
4. (info) ui_review_env.sh: dropping `/` from the escape set is correct for ERE; PW_VENV_DIR now computed only where used.
