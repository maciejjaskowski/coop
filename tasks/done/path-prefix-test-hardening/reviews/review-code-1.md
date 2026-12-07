# Code review 1: path-prefix-test-hardening (agents/REVIEW_CODE.md read in full)

## tidy-public-url-prefix-nits - APPROVED
- No comments in code. No magic constant: cap in config.yaml (`public_url.max_prefix_length: 200`), model `PublicUrlConfig` in storage.py, env override via the generic `INTERACTIVE_DOCS_PUBLIC_URL_MAX_PREFIX_LENGTH` (tested through `load_section`).
- Docs in sync: agents/coop-api.md (cap + env + default), agents/architecture.md (`public_url` section with env). CONTEXT.md: no new term needed.
- tach.toml `public_url depends_on storage`: justified. storage is the config home; every module reads config as `storage.X`; storage does not import public_url (no cycle). The access is through the public module attribute `storage.PUBLIC_URL`, not a private name. tach check passes.
- Test names carry `adr_0056` and live in tests/test_0056_hand_over_to_a_fresh_agent.py. Good.
- Finding 1 (nit, tidy-public-url-prefix-nits): the new test builds `"/" + "a" * (cap - 1)` etc. inline; fine, no constant needed.

## test-post-paths-behind-path-prefix-and-tidy-prefix-test-constants - CHANGES REQUESTED (minor)
- No comments. Constants named; one status floor.
- Finding 2 (low, test-post-paths...): test function and constants are placed mid-file between other tests (`HUB_THREAD_TITLE ... EXPECTED_POST_PATHS` block after the first test); group constants at the file top for consistency with the rest of the file.
- Finding 3 (low, test-post-paths...): `EXPECTED_POST_PATHS` repeats `/api/docs/archive` twice with the meaning (archive, unarchive) lost; name the two steps or build the list from named constants.
- Finding 4 (low, test-post-paths...): hard-coded `"/api/section"` and `"<p>Body</p>"` inline in the test; move to named constants.
- Test file name test_favicon.py has no ADR number (pre-existing; test names use `make_api_fetches_prefix_aware`, no ADR number). Not new, remark only.

## harden-markup-prefix-test-in-hostile-path-prefix - APPROVED
- Clean: `_` for the unused requested hosts, constant `ENCODED_MARKUP_PREFIX`. `FOREIGN_HOST` still used by other tests.

## test-bare-double-slash-and-triple-slash-page-paths - APPROVED with nit
- Finding 5 (low, test-bare-...): inline literal `"cdn.tailwindcss.com"`, `"cdn.jsdelivr.net"` in `ALLOWED_HOSTS`, and the `url_prefix + page_path if mount else ... lstrip("/")` expression is hard to read; extract a helper `page_url_path(...)`.
- Try/finally around `serve_prefixed` duplicates the fixture pattern; a fixture would be tidier (nit).

## Overall verdict: APPROVED (no blocking finding; findings 2-5 are style nits for a follow-up task)
Runs: non-UI pytest 548, scripts 151, bridges 112 passed; tach ok; both UI files green.
