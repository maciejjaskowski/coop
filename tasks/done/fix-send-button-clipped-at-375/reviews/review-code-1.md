# Code review round 1: fix-send-button-clipped-at-375

Commit d5e1fd2, diff vs upgrade. Verdict: APPROVED (nits only).

## Checklist (agents/REVIEW_CODE.md)
- Comments in code: none in the test file. OK.
- Magic constants: viewport is named `PHONE_VIEWPORT`; selectors are named constants. OK.
- agents/coop-api.md and agents/architecture.md flags: no code or API change, so they stay in sync. OK.
- Task file move todo -> review and prioritized.csv line removal: consistent. Implementation notes are accurate and give fail-without-fix evidence.

## Nits (non-blocking)
1. `SECTION_TITLES` is defined between fixtures. Move it up next to the other constants.
2. The doc title `"Phone"` and the `"Send"` label inside `SEND_BUTTON` are inline literals. Name the doc title, for example `DOC_TITLE`.
3. Test 3 (`#columns` row scrollWidth) overlaps test 2 for the single-column default. It is acceptable because it guards the row directly, as the task notes explain.
4. Duplication: the doc-seeding loop (`TestClient` + `/api/section`) repeats the one in `test_contents_panel_layout.py`, and `COMMENT_BOX` repeats in about 6 UI test files. A shared helper or conftest constant would help. This is a pre-existing pattern, so it is not a blocker.
5. Test 1 only checks `right <= width`. It does not check `left >= 0`. Optional.
6. The module overrides `viewport` as TESTING.md describes. OK.

## Not verified
I tried to run the UI test in the worktree: `uv run pytest` skipped because `playwright` is not installed in that .venv. I did not confirm the pass or fail result myself. I rely on the author's reported results.
