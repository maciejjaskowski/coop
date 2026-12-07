# Code review 1 - page-loader-hardening (branch task/page-loader-hardening, 3a4f167..c4eb7ae)

Overall verdict: CHANGES REQUESTED (1 required rename, rest non-blocking)

Gates: pytest (no UI) 552 passed, scripts 151, scripts/bridges 112, `tach check` OK, 2 new UI files green. REVIEW_CODE.md read in full.

## show-error-when-a-shared-script-fails-to-load - CHANGES REQUESTED
- 1. (required, show-error-when-a-shared-script-fails-to-load) Test names do not carry the ADR number although the task is ADR 0054: `tests/test_show_error_when_a_shared_script_fails_to_load.py` and `tests/ui/test_show_error_when_a_shared_script_fails_to_load.py`. Rename to `test_0054_show_error_when_a_shared_script_fails_to_load.py` (both dirs) and update the task file Implementation lines.
- 2. (non-blocking, show-error...) Duplicate magic strings: `"interactive-doc-lang"` now lives in `LOADER_LANGUAGE_KEY` (3 pages), `PAGE_LANGUAGE_KEY` (page-messages.js) and `UI_LANGUAGE_KEY` (doc main script); the language resolution in `loaderMessage` repeats `pageLanguage()`. Unavoidable inside the loader (page-messages.js may be the failing script) but worth one line in `agents/ui-inventory.md` so the next editor changes all copies. The static identical-loader test covers the three loader copies only.
- 3. (non-blocking, show-error...) UI test has inline WCAG constants in `luminance` (0.2126, 0.7152, 0.0722, 0.03928, 12.92, 0.055, 1.055, 2.4). Name them or reuse an existing contrast helper if one exists in `tests/ui`.
- 4. (non-blocking, show-error...) CONTEXT.md has no term for the "shared script" / "page main script" / loader failure banner; the code and ui-inventory use them. Add terms or keep ui-inventory as the single definition.
- Passed: no new code comments (template history entry v112 is the allowed exception); no new magic constants in the JS (named consts, keys literal in `data-i18n-text`); XSS (ADR 0051): banner HTML is a constant, texts set through `textContent`, no interpolation of page data; keys present in en.json, pl.json and both doc catalogs (static test checks all); `agents/ui-inventory.md` updated; architecture.md and coop-api.md need no change (no endpoint or flag change); no private cross-module imports (tests use `messages.load_catalogs`, `storage`).
- Template tag: claims v112 while upgrade is v113 (soon v114). Renumbering is non-blocking; the merge agent does it (history block entry, header line).

## investigate-404-on-api-state-for-new-doc-page - APPROVED
- 5. (non-blocking, investigate-404...) `storage.DATA_DIR.resolve()` is repeated 3 times in `routes_docs.py` (`get_state`, `serve_doc_asset` x2). Extract one helper (for example `storage.resolved_data_dir()`) so a fourth check cannot forget it; `groups.py` and `doc_dir` already resolve on their own.
- 6. (non-blocking, investigate-404...) The UI test creates its symlink in `tmp_path.parent` (outside the test's own dir); use a fixture-owned dir. Naming is fine: adr is none, so no number is expected.

## assert-the-three-page-script-loaders-stay-identical, add-static-test-that-loader-urls-carry-path-prefix, strengthen-each-page-loads-the-shared-script-test - APPROVED
- Tests only; named constants (`LOADER_BLOCK`, `SCRIPT_SRC_ASSIGNMENT`, `PREFIXED_ROUTE_URL`, `LOADER_CALL`); no comments; adr none so no number. All mutants killed twice (see feature review).
- Note: the loader-block regex ends at the first `\n</script>`; if a page gets a second head script before the loader the test would silently compare a different span. Acceptable.

## Bookkeeping - APPROVED
- Task files sit in `tasks/review/<name>.md` with `## Implementation`; todo copies of the two moved tasks were removed. Screenshots live under `tasks/review/show-error-when-a-shared-script-fails-to-load/screenshots/` (12 PNG).
