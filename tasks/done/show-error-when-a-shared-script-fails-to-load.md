---
ui_principle: No lost communication
adr: []
findings: []
severity: low
priority: P1
---

# Show a visible error when a shared script fails to load

## Problem
When a shared script fails to load, the page main script does not run. Index shows only a glyph, archive an empty body.

## Evidence
- Reviews of `replace-document-write-in-page-script-loading`, reports in `tasks/done/replace-document-write-in-page-script-loading/reviews/`.

## Acceptance criteria
- [ ] Index, archive and doc pages show a visible error message when a shared script fails to load.

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation
- Commit 0503d4a, template v112 (ADR 0054; renumbered to v115 in rework r1, to v117 at merge). Loader (same text in index, archive, doc): `loadSharedScripts` ends in `.catch(reportSharedScriptFailure)`; it shows a `role="alert"` banner (`#shared-script-error`) at the top with a message and a 44 px Reload button, then rethrows (main script still does not run; console error stays). The text is resolved in the loader itself (`loaderMessage`: stored language, then browser language, then English), because `page-messages.js` may be the script that failed. Keys `page.shared_script_failed` and `page.shared_script_reload` are in `_template/messages/en.json`, `pl.json` and the `MESSAGE_CATALOGS` of doc.html.
- doc.html: `MESSAGE_CATALOGS` moved from the page main script into its own classic script before it, so the loader can read it when the main script does not run. Version header, history entry and `agents/ui-inventory.md` updated.
- Colours: rose-900 on rose-50 text, white on rose-700 button (AA).
- Tests: `tests/test_0054_show_error_when_a_shared_script_fails_to_load.py` (4 static), `tests/ui/test_0054_show_error_when_a_shared_script_fails_to_load.py` (15: 3 pages x en/pl x 1440/375 banner visible, translated, button >= 44 px, banner inside viewport; contrast of text and button; Reload reloads). Mutants, each twice: no `.catch` (static and UI fail), button min-h-6 (UI fails), text-rose-200 (contrast fails).
- Regression UI files green: test_replace_document_write_in_page_script_loading 4, test_favicon 13, test_0054_language_switcher 14, test_0054_server_rendered_pages 11, test_0054_static_chrome_strings 16, test_0054_message_catalog 10, test_hostile_path_prefix 6, test_0051_sanitized_markdown 10.
- Screenshots: `tasks/review/show-error-when-a-shared-script-fails-to-load/screenshots/` (index, archive, doc; en/pl; 1440/375). The shared script is blocked by a route abort.
- Limits: a failure of the Tailwind CDN (not a shared script) is out of scope. If the page-messages.js fails on index/archive, the page body stays unstyled behind the banner. Template number is now v117 (renumbered after merging upgrade at v114).

## Rework round 1
- Merged `upgrade` (v114) into the branch; conflicts only in `_template/doc.html` (header, history block, the catalog script split). The claim is now v115 (v117 after the merge of v116), in the header, the history block (v112 to v114 entries of upgrade kept) and `agents/ui-inventory.md`.
- UI review U1 (medium): the banner is no longer `fixed`; it sits in the page flow (`shrink-0`) so nothing is covered. Index body is now `flex flex-col` and the pane wrapper `flex min-h-0 flex-1` (was `h-screen`), so the panes shrink by the banner height. U3: Reload has a `focus-visible` ring (ring-2, rose-900, offset 2 on rose-50).
- Code review: both test files renamed to `test_0054_show_error_when_a_shared_script_fails_to_load.py` (C1); ui-inventory says the language key is repeated on purpose (C2); WCAG constants named in the UI test (C3); CONTEXT.md terms **Shared script**, **Page main script**, **Loader banner** (C4).
- Feature review: the banner UI test is parametrized over the failing script (`page-messages.js` and `escape-html.js` on index and archive; `purify.min.js` and `escape-html.js` on doc). New tests: banner covers no content and adds no overflow (heading top is below banner bottom, 1440 and 375, three pages); focus ring contrast >= 3:1.
- Screenshots of the in-flow banner: `tasks/review/page-loader-hardening/screenshots/` (index and doc, 1440 and 375).
- Added UI test: index panes stay inside the viewport under the banner (fails with the old `h-screen` layout). UI file now 36 passed; regression: index_page_chrome 3, group_and_agent_id_in_doc_list 1, replace_document_write 4. Mutants (each run twice, all killed): banner `fixed` again on index, archive, doc; ring classes removed; old index layout; purify.min.js dropped from doc loader list; page-messages.js dropped from index list; `loaderMessage` returning `t(key)` (needs page-messages.js). Backend: state containment `True`, asset containment off, `resolved_data_dir` unresolved.

## Review
- Group task `page-loader-hardening` (five task files, merged together). Rounds: 2 (feature, code, UI). Final verdicts: feature APPROVED r2, code APPROVED r2, UI APPROVED r2 (commits ccfa98c, 3ec0811).
- Round 1: UI medium finding (fixed banner covered content; now in page flow, index body is a flex column), Reload focus ring, test file rename to `test_0054_...`, CONTEXT.md terms, banner test parametrized over the failing script, containment tests for `resolved_data_dir`.
- Round 2: no open findings. Non-blocking notes: `serve_doc_asset` calls `resolved_data_dir` twice (filed as follow-up); the in-flow banner takes 69 px (85 px at 375) of vertical space (INFO).
- Outcome: approved. Merge renumbered the template version claim from v115 to v117 (upgrade was at v116). Round-2 feature and code verdicts were given by the reviewers without separate report files; only `review-ui-2.md` exists.
- Reports in `tasks/done/page-loader-hardening/reviews/`, screenshots in `tasks/done/page-loader-hardening/` and `tasks/done/show-error-when-a-shared-script-fails-to-load/screenshots/`.
