# Feature review 1 - page-loader-hardening (branch task/page-loader-hardening, 3a4f167..c4eb7ae)

Overall verdict: APPROVED (3 non-blocking notes)

Checks run: `pytest -q -p no:tach --ignore=tests/ui` 552 passed; `scripts` 151 passed; `scripts/bridges` 112 passed; `tach check` OK. UI: `test_show_error_when_a_shared_script_fails_to_load.py` 15 passed; `test_investigate_404_on_api_state_for_new_doc_page.py` 1 passed. Mutants on `git archive` copy, each run twice (all killed unless noted below).

## assert-the-three-page-script-loaders-stay-identical - APPROVED
- Test `test_the_three_page_loaders_are_textually_identical` compares the loader block of index, archive, doc. Mutant `async = true` in index.html: fails twice. Limit (text compare only) is stated in the task and acceptable.

## add-static-test-that-loader-urls-carry-path-prefix - APPROVED
- `test_every_loader_script_url_carries_path_prefix`: mutants `script.src = route` in doc.html and in archive.html each fail twice. Shared commit 3a4f167 is explained in the task file.

## strengthen-each-page-loads-the-shared-script-test - APPROVED
- Mutants: archive route renamed in the `loadSharedScripts([...])` call, and index URL kept only in a trailing comment: both fail twice. Criterion met.

## investigate-404-on-api-state-for-new-doc-page - APPROVED
- Root cause is credible. `storage.doc_dir` returns `(DATA_DIR / slug).resolve()`; `get_state` and `serve_doc_asset` compared it to the unresolved `DATA_DIR`, so any `DATA_DIR` containing a symlink 404s on every doc. Production resolves the dir at start (`app.py` main path), so only hand-set `storage.DATA_DIR` (tests, probes) is hit. Reproduced: the 3 backend tests fail with each of the 3 `.resolve()` calls reverted (separately), pass with them; UI test fails twice with all reverted, passes with the fix.
- Per-request `.resolve()` is acceptable: one lstat chain on a short path, called once per `/api/state` poll (2.5 s per open tab) and per asset. It also must be per request because tests `monkeypatch.setattr(storage, "DATA_DIR", ...)`.
- 1. (non-blocking, task 404) The original report's exact setup is still unproven (task admits it). Pytest `tmp_path` is already resolved, so the plain `hub` fixture does not 404: I ran the UI test without the symlink on HEAD and it passes. Acceptance "cause is known" is met for the symlink case only; the task file says so. Keep as is.
- 2. (non-blocking, task 404) `test_state_of_an_unknown_doc_is_still_404` does not guard the containment check: mutant `state_file.exists() and ...` -> `True` survives (3 passed twice), because `load_doc_state` returns None anyway. Equivalent today; no containment-escape test exists for the new `.resolve()` form (a symlink inside DATA_DIR pointing outside should still 404 on the asset route).

## show-error-when-a-shared-script-fails-to-load - APPROVED
- Index, archive, doc each show `role="alert"` `#shared-script-error` with translated text (en, pl) and a 44 px Reload button; `MESSAGE_CATALOGS` is a classic script defined before the main script on every page, and the loader waits for DOMContentLoaded when the parse is still running. 15 UI tests pass. Mutants (twice each): no `.catch` on archive (static fails), no `role="alert"` on doc (static fails), pl key removed from doc catalog (static fails), empty pl.json text (static fails), index button `min-h-6` (UI fails), pl.json fine.
- page-messages.js as the failing script (asked): I copied the UI test with `**/_template/page-messages.js` aborted. Index and archive: banner shows, translated, all assertions pass (8 of 8 cases). Doc does not load page-messages.js at all (it loads `vendor/purify.min.js` and `escape-html.js`), so aborting it changes nothing there; with `purify.min.js` aborted the 4 doc cases pass. Works.
- 3. (non-blocking, show-error) The shipped UI test aborts only `escape-html.js`. The design reason for `loaderMessage` (page-messages.js may be the failing script) has no test. Add a parametrization that aborts `page-messages.js` (index, archive) and `purify.min.js` (doc).
- 4. (non-blocking, show-error) Task limit stays true: with page-messages.js failed, index/archive body is unstyled behind the banner. Acceptable for the stated scope.
