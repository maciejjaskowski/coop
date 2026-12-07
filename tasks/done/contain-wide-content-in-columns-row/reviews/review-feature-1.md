# Feature review 1: contain-wide-content-in-columns-row (5a7df44)

Verdict: APPROVED

## Acceptance criteria
- [x] Decision recorded in the task file: the section content scrolls inside its card. Matches the code (`overflow-x-auto` on the `.prose` block).
- [x] UI test seeds a wide unbreakable table at 375x800 and asserts: columns row and page do not overflow, card stays in the row, content block scrolls.

## Evidence
- `tests/ui/seeding.py` exists on the branch base (added in 93b2176, share-ui-test-seeding-helpers). `seed_doc(doc_title, section_titles, section_html)` matches the test's use.
- `tests/ui/test_contain_wide_content_in_columns_row.py`: 3 passed (one file, real Chrome, sandbox off).
- Mutation on a `git archive` copy under $TMPDIR (removed `overflow-x-auto` from the two `.prose` blocks): 2 failed, 1 passed. Matches the claim in the task.
- Backend `pytest --ignore=tests/ui`: 363 passed, 7 failed. All 7 are `tests/test_token_usage.py` with `PermissionError` on a socket (sandbox). With sandbox off the file gives 9 passed. Not a regression. `scripts`: 111 passed. `scripts/bridges`: 91 passed.
- Live check at 375/768/1440 (see review-ui-1.md): columns row, its parent and the page overflow 0 px; the table scrolls in its card.

## Findings (non-blocking)
1. The tab-pane change (`tabPaneHtml`) has no test. Only the section body path is tested. Add a case if tabs are cheap to seed.
2. Template version mismatches: ignored by instruction.
