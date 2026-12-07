---
ui_principle: Consistency
adr: []
findings: []
severity: low
---

# Replace document.write when loading the shared page scripts

## Problem
The pages load `/_template/escape-html.js`, `page-messages.js` and `vendor/purify.min.js` through `document.write` so the URL can carry `PATH_PREFIX` and keep the script order. `document.write` is deprecated and blocks parsing. Found in the feature review 1 of make-api-fetches-prefix-aware (nit 3).

## Acceptance criteria
- [ ] The shared scripts load in the same order and with the prefix, without `document.write`.
- [ ] No page behind a prefix has a failed request or console error.

## Test plan
- The existing prefix tests in `tests/ui/test_favicon.py` stay green.

## Implementation
- `index.html`, `archive.html`, `_template/doc.html` (template v109): the head script defines `loadSharedScripts(routes)` and `runPageMainScript()`. Shared scripts load as script elements with `async = false` (execution order kept, `PATH_PREFIX` applied). The page main script sits in `<script type="text/plain" id="page-main-script">` and runs after all shared scripts loaded. No `document.write` is left.
- Order: index/archive load `page-messages.js` then `escape-html.js`; doc loads `vendor/purify.min.js` then `escape-html.js`.
- `agents/ui-inventory.md` updated. `tests/test_0051_shared_escape_html.py` check changed to the new loader call form.
- New tests: `tests/test_replace_document_write_in_page_script_loading.py` (3), `tests/ui/test_replace_document_write_in_page_script_loading.py` (4: every page behind a prefix, order, zero `document.write` calls, no failed response, no console error, `escapeHtml` defined; hub main script ran).
- Tests run: backend 504 passed; scripts 149; scripts/bridges 110; tach ok; UI: new file 4, test_favicon 13, test_hostile_path_prefix 6, test_0054_server_rendered_pages 11, test_0054_static_chrome_strings 16, test_0054_language_switcher 14, test_0051_sanitized_markdown (passed), test_0051_titles_in_doc_list_and_archive 2. Mutants on the static tests (reintroduce document.write, swap order, drop async=false) each failed twice.
- Screenshots: `screenshots/` (index, archive, doc at en 1440 and 375).

## Open questions / limits
- The main script now runs after a network round trip for the shared scripts, so a test must not read page globals right at `domcontentloaded`. Wait for `load`.
- If a shared script fails to load, the main script does not run (an unhandled rejection shows in the console).
- Loader code is repeated in the three head scripts (the shared file cannot load itself).
- Template number 109 may clash with other in-flight tasks; the merge agent renumbers.

## Review
Round 1 (commit 675d436, template v109): feature APPROVED, code APPROVED, UI APPROVED. Findings (all non-blocking): loader code repeated in three pages; `test_each_page_loads_the_shared_script` weakened; failed shared script shows no visible message; pre-existing 404 on `GET /api/state?doc=<slug>` for a new doc page. Mutants: re-add document.write, swap order, async=true killed by static tests; drop PATH_PREFIX killed only by the UI test. Reports in `tasks/done/replace-document-write-in-page-script-loading/reviews/`.
Follow-ups: assert-the-three-loader-copies-stay-identical, add-static-test-loader-urls-carry-path-prefix, strengthen-shared-script-loaded-test, investigate-404-on-api-state-for-new-doc-page, show-error-when-shared-script-fails-to-load.
Outcome: merged.
