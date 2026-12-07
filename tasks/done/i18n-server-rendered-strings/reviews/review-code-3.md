# Code review 3: i18n-server-rendered-strings (commit 8ea069d vs 68fb904)

Verdict: APPROVED

Note: review-code-2.md was not found in tasks/review/i18n-server-rendered-strings/. The MUST was taken from the task brief.

## MUST: catalog cache isolation
- tests/test_0054_server_rendered_catalog.py has an autouse fixture `fresh_catalog_cache` that calls `messages.load_catalogs.cache_clear()` before and after each test.
- `test_key_missing_in_a_language_falls_back_to_english` works on `copy.deepcopy(messages.load_catalogs())`.

## Mutation proof (git archive copy in $TMPDIR; real worktree not touched)
Order: test_key_missing..., test_polish_catalog_translates_the_not_found_page_texts, test_catalogs_have_equal_key_sets; `-p no:randomly`.
- Real commit: 3 passed.
- Mutant (deepcopy reverted to shared dict, fixture removed; confirmed by grep): 2 failed (polish not-found test, equal key sets test), 1 passed. The shared cache is polluted, so the fix is needed and effective.

## ADR 0054
One line added (hub reads catalogs once per process; restart needed). Status unchanged.

## Hygiene
No comments added, no magic constants. Import `copy` is used.

## Backend suite
`pytest -q -p no:tach --ignore=tests/ui`: 460 passed, 7 failed. All 7 are tests/test_token_usage.py (sandbox EPERM noise). UI not run, as asked.
