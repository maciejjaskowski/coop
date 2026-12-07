# Feature review 1: collapse-leading-slashes-in-path-prefix-and-test-hostile-prefix

Commit 5396604. Verdict: APPROVED

## Acceptance criteria
1. `PATH_PREFIX` never starts with `//` on the three pages: met. `index.html`, `archive.html` and `_template/doc.html` use `location.pathname.replace(LEADING_SLASHES, "/").replace(PAGE_FILE_SUFFIX, "")`. These are the only three derivations: `rg location.pathname` finds no other one (no use in `_template/page-messages.js`; `index.html:192` uses `window.location.href` only to parse a query string).
2. Markup-prefix UI test: met (`test_markup_prefix_injects_no_element_and_no_dialog`, 3 pages): no `img[src=x]`, no dialog, `escapeHtml` is a function.
3. `//` page path UI test: met (`test_double_slash_page_path_sends_no_request_to_another_origin`, 3 pages): no request to `evil.example`, and `PATH_PREFIX == "/evil.example/x"`.

## Edge cases (regex run in Python, same patterns)
- `/` gives empty prefix. `//` gives empty. `///` gives empty. `///a` gives `/a`. `//a/` gives `/a`. `//evil.example/x/archive.html` gives `/evil.example/x`.
- Trailing slash `/pfx/` gives `/pfx` (unchanged). `/pfx/index.html` gives `/pfx` (unchanged).
- Without a prefix nothing changes: screenshots at `/` mount are byte identical to the `upgrade` baseline (see review-ui-1.md).

## Findings
1. (nit) The tests cover `//evil.example/x`, not the bare `//` path or `///a`. I checked those by hand; they are right. A parametrised case for `//` would pin the "bare `//` gives empty prefix" claim from the Implementation notes.
2. (nit) The markup-prefix test is a regression guard only (see review-code-1.md finding 1). Acceptable: the criterion asks for exactly those assertions, and the browser percent-encodes the markup, so no test can fail without a code change that decodes it.
3. (info) An interior double slash (`//x//y/doc.html` gives `/x/`) leaves a prefix with a trailing slash. It is same origin, so it is outside the task scope.

## Mutation check (git archive copy, collapse removed from one page at a time)
- `index.html` only: `test_double_slash...[/]` fails (1 failed, 5 passed).
- `archive.html` only: `...[/archive.html]` fails.
- `_template/doc.html` only: `...[/{slug}/doc.html]` fails.
- Each page has its own failing test. The 3 markup tests pass in every mutant (guard only).

## Tests run
Backend `pytest -q -p no:tach --ignore=tests/ui`: 501 passed. `tests/test_template_version_tagging.py`: 4 passed. UI `test_hostile_path_prefix.py`: 6 passed. UI `test_favicon.py` (holds the prefix-aware tests): 13 passed.
