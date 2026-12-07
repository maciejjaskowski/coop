---
ui_principle: No surprises
adr: []
findings: []
severity: low
priority: P2
---

# Tidy path-prefix test nits

## Problem
Non-blocking findings from the review of path-prefix-test-hardening. All are style or robustness nits in `tests/ui/test_favicon.py`, `tests/ui/test_hostile_path_prefix.py` and `storage.py`.

## Acceptance criteria
- [ ] In the archive/unarchive POST test, each click is wrapped in `expect_response`, so a 4xx or 5xx is seen before `page.goto`.
- [ ] The new constants of that test sit at the top of the file with the other constants.
- [ ] The repeated `/api/docs/archive` literal in `EXPECTED_POST_PATHS` is named, so archive and unarchive keep their meaning.
- [ ] `/api/section` and the HTML body `<p>Body</p>` are named constants.
- [ ] In the double/triple-slash test: the CDN host literals are named, the URL-building expression is extracted to a helper, and the try/finally around `serve_prefixed` is a fixture.
- [ ] `public_url.max_prefix_length` has an upper bound in its config model (or the decision to keep only `ge=1` is documented).

## Test plan
- Run `tests/ui/test_favicon.py` and `tests/ui/test_hostile_path_prefix.py`.
- Run the non-UI pytest suite for the config bound (add a test for a value above the bound).

## Implementation
- `tests/ui/test_favicon.py`: archive and unarchive clicks each wrapped in `expect_response` (helper `click_and_expect_success`, asserts status below `ERROR_STATUS_FLOOR`); the test constants moved to the top of the file; `ARCHIVE_ROUTE`, `UNARCHIVE_ROUTE`, `GROUPS_ROUTE`, `DOCS_ROUTE`, `SECTION_ROUTE` and `SEEDED_SECTION_HTML` named.
- `tests/ui/test_hostile_path_prefix.py`: `TAILWIND_CDN_HOST` and `JSDELIVR_CDN_HOST` named; URL building extracted to `collapsed_url_path`; try/finally replaced by fixture `collapsing_prefixed_hub_factory`.
- `max_prefix_length`: took the "decision documented" branch. `agents/architecture.md` now says only the lower bound 1 is enforced, on purpose. No change to `storage.py`, because this batch allows no product code.
- Tests run: `scripts/ui_review_env.sh run` on `tests/ui/test_favicon.py` (14 passed) and `tests/ui/test_hostile_path_prefix.py` (12 passed), one at a time.
- Open question: if the owner wants an upper bound in `PublicUrlConfig` (for example `le=2000` like `SlugConfig`), that is a small product-code task with a config-load test above the bound.
- Limits: no mutation run for the `expect_response` status check (a server-side 5xx would be needed).

## Review
Round 1: feature APPROVED, code APPROVED (low non-blocking findings, filed as follow-ups), UI N/A (tests, docs and a template header comment only). Reports in `tasks/done/test-and-doc-tidy/reviews/`.
Merge: `upgrade` merged into the branch (batch `test-and-doc-tidy`, six tasks); no template body change, so no version renumber. CSV regenerated.
