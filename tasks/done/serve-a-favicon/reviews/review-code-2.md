# Code review 2: serve-a-favicon (rework 1, commit 3262564)

Verdict: CHANGES REQUESTED (two nits, no functional problem)

## Earlier findings
Prior file: `review-feature-1.md` (low findings 1-3; no separate code-review file existed).
- Finding 2 (no Cache-Control): FIXED. `routes_docs.py` sends `public, max-age=<storage.FAVICON.max_age_seconds>`. The value comes from `config.yaml` `favicon.max_age_seconds: 86400`, with env override `INTERACTIVE_DOCS_FAVICON_MAX_AGE_SECONDS` via `load_section`. `FaviconConfig` and `Config.favicon` follow the pattern of the other sections.
- Finding 3 (test asserts status 200): FIXED.
- Finding 3 (long docstring lines in `app.py`): NOT FIXED. The rewrap moved the long text to line 63, which is 104 characters (the limit used in the rework note is 100). Line 183 has 107 characters, but it existed before this task.
- Finding 1 (link tag): DEFERRED correctly. `tasks/todo/declare-favicon-link-in-pages.md` exists and has a row in `tasks/prioritized.csv`.

## Checklist
- Comments in code: none added. `tests/test_favicon_endpoint.py` has none.
- Magic constants: none. The max-age is in config. The test constant `CUSTOM_MAX_AGE_SECONDS` is named. `FAVICON_FILE_NAME` is named.
- Env access: only through `load_section` in `storage.py`. The route reads `storage.FAVICON`.
- `agents/coop-api.md`: has no favicon entry and does not describe it; the endpoint is a static asset. Acceptable (no mismatch).
- `agents/architecture.md`: config sections are in sync (`favicon` listed with key and meaning). Nit: a comma is missing between the `drafts` item and the `favicon` item.
- Config documented: `config.yaml` and `architecture.md` both list it.
- Test file names: no ADR is involved (`adr: none`), so no number rule applies.

## Tests
- `.venv/bin/python -m pytest -q -p no:tach`: 313 passed, 1 skipped.
- Mutation (temp copy of HEAD under $TMPDIR, worktree untouched): replaced the configured max-age with a literal `1` in the route. `test_favicon_is_publicly_cacheable_for_the_configured_max_age` and `test_favicon_max_age_can_be_overridden_by_env` both fail. The tests assert the intended thing.
- Weak point (nit): `test_favicon_is_publicly_cacheable...` compares with `storage.FAVICON.max_age_seconds`, so it cannot catch a wrong config default. Acceptable because the env test uses a different value.
- The UI test change (load plus double `requestAnimationFrame`) was not run here (Playwright is not installed in this venv).

## Requested changes
1. `src/interactive_docs/app.py` line 63: rewrap the docstring to 100 characters or less.
2. `agents/architecture.md`: add the missing comma after the `drafts` item.

## Housekeeping
Stray dir `--log-level/` deleted from the worktree root. Hubs 8161 and 8123 were not touched. This file is not committed.
