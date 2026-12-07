# Feature review 1: share-h1-class-constant-in-title-tests

Commit 08d0021 vs upgrade. Verdict: APPROVED

## Acceptance criteria
- [x] One shared constant holds the h1 class string: `TITLE_H1_CLASS` in `tests/conftest.py`, exposed by fixture `title_h1_class`.
- [x] Both tests use it: `test_escape_doc_title.py` and `test_harden_doc_page_placeholder_substitution.py` take the fixture. `rg` finds no other copy of the string in tests.

## Checks
- Constant value "min-w-0 break-words text-xl font-bold" equals the h1 in `_template/doc.html` line 821.
- Tests: 6 passed (`pytest -q -p no:tach` on both files).
- Mutation on a `git archive` copy under $TMPDIR (worktree untouched): `"DOC_TITLE": escape_html(title)` changed to `"DOC_TITLE": title` in `src/interactive_docs/routes_docs.py`. Result: 2 failed (`test_hostile_title_is_escaped_in_served_page`, `test_normal_title_with_ampersand_and_quotes_is_escaped_once`), 4 passed. The 4 passes are the placeholder tests: their titles hold no HTML characters, so escaping does not change them. Expected.

## Findings
Blocking: none.
Non-blocking:
1. The constant is hard-coded, not derived from the template. If the template h1 class changes, both tests fail until one constant edit. This meets the task (one edit instead of two). Optional later: read the class from `_template/doc.html`.
