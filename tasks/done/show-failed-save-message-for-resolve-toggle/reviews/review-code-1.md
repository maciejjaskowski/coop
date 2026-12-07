# Code review, round 1: show-failed-save-message-for-resolve-toggle

Commit ef8a92b, against `agents/REVIEW_CODE.md`.

## Checks
- Comments in code: none added in JS or Python. The only new comment text is the `v72` line in the template changelog block. That block is the template's mandated version history (`tests/test_template_version_tagging.py`), so it is fine. Text is consistent with the change and the version is max+1 = 72 (merge agent renumbers if another task takes 72).
- `textContent` is used for the message (ADR 0051). No `innerHTML`. The hostile-title test proves it.
- ui-inventory: updated, matches the code (`#resolve-save-error`, role=status, textContent, cleared on next click). Does not say where the message is placed relative to the viewport; update if finding 2 changes the placement.
- `agents/coop-api.md`: no API change, in sync. `agents/architecture.md` flags: no flag change, in sync.
- Test file name matches ADR 0053. Test names end in `_adr_0053`. Good.
- Test constants `SAVE_ERROR`, `SAVE_FAILED_PHRASE`, `SERVER_ERROR_STATUS` are named. Good.

## Findings
1. (minor) Message text is a template literal inside `resolveSaveFailedMessage()`: `... was not saved. The section is as before.` The test repeats a part of it as `SAVE_FAILED_PHRASE`. No named constant or catalog. Other UI strings in the template are inline too (labels "Resolve", hints), so this follows local style. Preferred: a named constant (for example `RESOLVE_SAVE_FAILED_SUFFIX`) so test and code share one source. Not blocking if the owner accepts the local style.
2. (minor) `test_failed_save_shows_a_status_message_naming_the_section_adr_0053` assigns `slug, ids = thread` and never uses `slug`. Use `_, ids = thread`.
3. (minor) The same `page.wait_for_function("selector => document.querySelector(selector).innerText.length > 0", ...)` line is copied in two tests. Extract a helper, for example `wait_for_save_error(page)`.
4. Fallback `section ? section.title : sectionId` shows a raw id when the section is gone. Acceptable. No test. Optional.
5. (follow from UI/feature review) If the placement of the message changes, ui-inventory and the template version comment must change with it.

Backend suite 349 passed, 1 skipped. UI file 14 passed.

Verdict: APPROVED
