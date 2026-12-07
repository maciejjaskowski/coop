# Code review 2: i18n-move-static-chrome-strings (rework a54941f, ADR 0054)

Checked against agents/REVIEW_CODE.md.
- Comments: the rework adds no code comments; only the existing template version-history block is extended (allowed). The stale `taskStatusCountsHtml` comment was removed with the function.
- Magic constants: none. Message keys live in `TASK_STATUS` (`labelKey`, `summaryParameter`) and `UNSENT_NOTE_KEY`; test strings are named constants. No inline status text left (`showStatus` keeps `statusMessage`, redrawn in `setUiLanguage`).
- Safety: banner and status use `textContent`; task labels and attach title go through `escapeHtml`/`tHtml`. Unknown task status falls back to the raw (escaped) status.
- Plural keys: pl has one/few/many/other for both `offline.unsent_*` keys (other repeats many, fine); en one/other. Verified through `t()` for 1, 2, 5, 12, 22, 25.
- Tests: `test_0054_catalog_keys.py` now reads `labelKey`, `key`, `showStatus`, `UNSENT_NOTE_KEY`; unused-key allowlist is narrow (`language.name.*`). Five new UI tests are in the file matching ADR 0054. Weakness (non-blocking): the tasks UI test renders only 2 statuses; all four were verified manually here.
- Docs: agents/ui-inventory.md updated (key groups, `status.disconnected`). coop-api.md and architecture.md flags unaffected.
- Mutation checks on `git archive` copies under $TMPDIR: deleting `tasks.status.review` from pl fails 2 catalog tests; removing the `showStatus(...)` redraw in `setUiLanguage` fails `test_status_line_follows_the_language`. Both caught.
- Test runs: backend 374 passed, scripts 111, bridges 91; UI static chrome 16, switcher 14, catalog 10, all passed.
- Non-blocking: template version mismatch with upgrade.

## Verdict
APPROVED
