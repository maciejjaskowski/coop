# Feature review 1: path-prefix-test-hardening (4 tasks, ad56043..a84f2b3)

UI review: N/A. `git diff upgrade...HEAD --stat` shows no `_template/` or page markup change (only src/*.py, config, docs, tach, tests, task files).

Runs: pytest (non-UI) 548 passed; scripts 151 passed; scripts/bridges 112 passed; tach check ok; tests/ui/test_favicon.py 14 passed; tests/ui/test_hostile_path_prefix.py 12 passed.

## tidy-public-url-prefix-nits (ADR 0056) - APPROVED
- Cap: `path_prefix` compares the RAW header length with `storage.PUBLIC_URL.max_prefix_length` and returns "" (ignored, not truncated). This matches the task ("ignores a value longer than a fixed cap") and ADR 0056 (plain-path-only, otherwise ignore). Raw length is sound: it is the cheapest check and it runs before the split. Trailing and repeated slashes count; that is the answer to the task's open question and is acceptable.
- Boundary is tested: `"/" + "a"*(cap-1)` (length == cap) is used; `"/" + "a"*cap` (cap+1) is ignored. Both onboarding and agents.md covered. Config range test (0, -1, abc fail at load) present.
- Mutation (mine, each twice, git archive copy): `>` to `>=`: 1 fail both times (boundary test works); cap check replaced by `if False`: 2 fail both times.
- Import order fixed in hand_over.py; coop-api.md line wrapped and cap documented; architecture.md config section lists `public_url`. All three AC met.
- Nit (non-blocking): `max_prefix_length` has no upper bound (`ge=1` only); consistent with other sections, so only a remark.

## test-post-paths-behind-path-prefix-and-tidy-prefix-test-constants - APPROVED
- New test clicks add-group, new thread, archive (hub), unarchive (archive page), and comment (doc page) behind `/hubprefix`; asserts no failed response AND the exact POST path list. Not vacuous: my mutants (archive.html unarchive fetch made absolute; doc.html comment fetch at line 5565 made absolute), 2 runs each, the new test failed both times.
- One floor constant remains (`ERROR_STATUS_FLOOR`); `FAILED_API_REQUEST_FLOOR` removed. Animation-frame wait replaced by `networkidle` (load tests) and `expect_response` (comment). AC met.
- Finding 1 (low, test-post-paths...): after clicking archive and unarchive the test calls `page.goto` at once. The POST may be aborted by the navigation, so a failing response would not be seen (the request event is still recorded, so a wrong path is still caught, but a 4xx/5xx would not be). Wait for the response (`expect_response`) around those two clicks.
- Finding 2 (low, test-post-paths...): `dialog.accept(HUB_GROUP_NAME)` accepts every dialog. Fine now; only note.

## harden-markup-prefix-test-in-hostile-path-prefix - APPROVED
- Test now asserts `PATH_PREFIX == "/%22%3E%3Cimg%20src=x%20onerror=alert(1)%3E"`; the vacuous `FOREIGN_HOST not in requested_hosts` assertion is gone. Both AC met. Implementer's decodeURI mutation (3 of 3 fail) is plausible; I did not repeat it.
- Limit accepted: value is the Chromium encoding.

## test-bare-double-slash-and-triple-slash-page-paths - APPROVED
- Parametrised 3 pages x (`//` -> "", `///a` -> "/a"); asserts exact `PATH_PREFIX`, no leading `//`, hosts subset of loopback + two CDNs, no dialog, `escapeHtml` defined. Behind CollapsingProxy, as the merged collapse-leading-slashes task does. AC met. Not vacuous: asserts exact expected prefix (a missing collapse gives "//" or "//a").
- Finding 3 (low, test-bare-...): the host allow-list admits the CDN hosts, so a request to a CDN passes; acceptable because pages load them.
- Not re-mutated by me (implementer reports 6 of 6 fail).

## Overall verdict: APPROVED
Findings 1-3 are non-blocking nits.
