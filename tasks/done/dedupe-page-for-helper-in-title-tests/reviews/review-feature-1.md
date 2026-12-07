# Feature review 1: dedupe-page-for-helper-in-title-tests (48d1cb3)

Verdict: APPROVED

Blocking: none.

Checks
- Fixture `page_for` in tests/conftest.py (factory over `client`) has the same body as both removed helpers (POST /api/docs, GET /{slug}/doc.html, .text). Behaviour identical.
- Both test files use the fixture; no local `page_for` left (rg). Call sites changed from `page_for(client, t)` to `page_for(t)`.
- Commit 48d1cb3 holds: task file move todo->review (+Implementation section), conftest.py, both test files. git status clean. No empty-dir artifact.
- Tests: escape file 2 passed; harden file 4 passed. `--ignore=tests/ui`: 438 passed, 7 failed, all in tests/test_token_usage.py. Same 7 fail on parent 48d1cb3~1 (git archive copy), so pre-existing and unrelated.
- Mutation (archive copy in $TMPDIR/mut, fixture returns "x"): 3 of 6 tests fail as expected.

Non-blocking
1. test_title_placeholder_is_not_substituted_with_config survived the mutation: it compares two counts, both 0 when the page is wrong. Pre-existing weakness, not from this change. Consider a follow-up task.
2. 7 pre-existing failures in tests/test_token_usage.py (cache_creation_series). Unrelated.
