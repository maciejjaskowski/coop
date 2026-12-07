# UI review 1: replace-document-write-in-page-script-loading (commit 675d436)

Verdict: APPROVED

## Checked (real Chrome via Playwright, ad-hoc script + tests)
- Pages index, archive, doc; without prefix and behind `/hubprefix`; en and pl; widths 1440/768/375 (36 combinations).
- All render. scrollWidth equals viewport width everywhere (no overflow). `escapeHtml` is a function on every page. `<html lang>` and titles are correct in en and pl.
- Index and archive: zero console errors, zero failed requests, zero page errors, with and without prefix.
- Shared scripts: order and prefix covered by the new UI test (passes). No `document.write` left in HEAD (git grep).
- Tests: tests/ui/test_replace_document_write_in_page_script_loading.py 4 passed; tests/ui/test_hostile_path_prefix.py 6 passed.

## Findings
1. (nit, not a blocker, not caused by this change) A freshly created doc page logs a 404 for `GET /api/state?doc=<slug>` plus a console error about 300 ms after load, with and without prefix. The test does not see it because it checks earlier. The state endpoint and poll code are not touched by this commit. Suggest a separate task if the 404 for a new doc is unwanted.
2. (note, behaviour on failure) With `escape-html.js` blocked: the console shows "shared script failed to load: /_template/escape-html.js" (good, explicit message, not an unhandled rejection). The page main script does not run. Index shows only the "◂" glyph (1 char of text), archive shows an empty body, doc shows only the title heading. The user sees a blank or dead page with no visible error message. Same result with and without prefix. Acceptable per the task's "Open questions"; a visible fallback message is a possible follow-up.
3. (nit) No flash of unstyled content seen: CSS stays in the head and is not affected. The main script now waits for the network round trip, so the dynamic parts appear a little later than before; no visible layout shift at the 300 ms check.

No principle violations (View Utilization, Touch targets, etc.) are introduced: the change touches script loading only.
