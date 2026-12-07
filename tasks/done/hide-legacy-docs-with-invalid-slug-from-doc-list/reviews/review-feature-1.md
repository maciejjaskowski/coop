# Feature review, round 1 (commit a754aab)

- Acceptance criterion "a doc with an invalid slug does not lead to a raw JSON page from the doc list": MET. `list_docs` skips folders whose name fails `storage.DOC_SLUG_PATTERN.fullmatch`, for the active and archived lists (one filter before the archived check). The doc list cannot link to a slug that `/<slug>/doc.html` answers with 404.
- Decision matches the task ("do not list" was one of the two allowed options). Hiding, not renaming: no folder is renamed or moved; data stays on disk.
- Tests: `tests/test_0051_hide_legacy_docs_with_invalid_slug_from_doc_list.py`, 2 tests, both pass.
- Mutation (git-archive temp copy, filter lines removed): both tests FAIL (`2 failed`). So each test catches the bug, active and archived. Temp copy deleted.
- No regression for valid slugs: the first test also lists `valid-doc` and expects exactly `["valid-doc"]`. Full backend suite (`--ignore=tests/ui`): 351 passed.
- Not run: UI tests (machine load, per instruction).

Verdict: APPROVED
