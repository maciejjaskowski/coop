# Code review 1: persist-drafts-across-reload (ff172b9, base 87cdfe7)

Verdict: CHANGES REQUESTED (3 small items)

## Checks run
- pytest -m "not ui": 276 passed, 1 skipped, 7 failed (only tests/test_token_usage.py, known sandbox failures).
- tests/ui/test_0017_persist_drafts.py NOT executed: playwright is not installed in this venv, so tests/ui/conftest.py skips the directory. Reviewed by reading only.
- tach check: ok. ty: no diagnostics in storage.py or the new test (234 pre-existing repo-wide).
- No code comments added. Template version bumped to 54 (2026-12-06).
- No magic constants: config.yaml `drafts:` + DraftsConfig via _load_section; env override INTERACTIVE_DOCS_DRAFTS_<KEY>.
- {{DRAFTS_CONFIG}} injected via model_dump_json() at routes_docs.py:325, same as OUTBOX (operator config, int/str; not user input). The two hand-filled-placeholder tests (tests/test_doc_html_template_copy.py:12, tests/test_sensitive_mode.py:13) changed correctly.
- CONTEXT.md, prd, ui-inventory, architecture index and Configuration section are in sync.

## Items
1. agents/coop-api.md:173-175 documents the outbox config section and env override but not `drafts` (INTERACTIVE_DOCS_DRAFTS_<KEY>). Add one sentence.
2. _template/doc.html discardDraftIfSent() (~line 3380): always cancels the pending save timer. If the user typed more after pressing Send and before hub confirmation, that text loses its timer and is neither debounced nor flushed on pagehide: lost on reload. Cancel the timer only when the box was cleared (or reschedule when box.value is non-empty). Add a test.
3. Minor: composeBoxFor() (~line 3355) duplicates the querySelector in clearComposeBox() (line 3423); reuse it. Unused `slug` unpacking in several tests in tests/ui/test_0017_persist_drafts.py (use `_`).

## Notes
- No ADR 0051 in base (index goes 50 -> 52); confirm intended.
- Test docstring says "ADR 0017 (amended)" but ADR 0017 is not edited; consider "see ADR 0052".
- Run tests/ui with playwright before merge.
