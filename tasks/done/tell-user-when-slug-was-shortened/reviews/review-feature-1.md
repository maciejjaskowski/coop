# Feature review, round 1: tell-user-when-slug-was-shortened (commit b49f51a)

Checked against `tasks/review/tell-user-when-slug-was-shortened.md`.

## Result per criterion
- Response field: `POST /api/docs` returns `slug_shortened` (`routes_docs.py:314`). PASS.
- True only when the full slug exceeds `slug.max_length`: `slug_is_shortened` compares `len(_full_slug(title))` with `SLUG.max_length`. A title that only loses a trailing dash after the cut still counts as shortened (test covers it). PASS.
- Dedupe suffix does not set it: `test_duplicate_title_suffix_is_not_reported_as_shortened` passes; the flag uses the title, not the deduped slug. PASS.
- Notice in `index.html`: `#new-doc-notice` is shown after create (form path and per-group "+ Add thread" path, both via `createDoc`). Real browser at 3 widths: shown for a long title, hidden after the next short title. PASS.
- XSS: notice uses `textContent`, not `innerHTML`. No HTML parsing, so ADR 0051 is satisfied without `escapeHtml`. The slug is also restricted to `SLUG_CHARACTERS`. PASS.
- Tests: backend `353 passed, 1 skipped`. UI file: `2 passed`.
- Mutation check (git archive copy in `$TMPDIR`, `slug_is_shortened` changed to `return False`): 2 tests in `tests/test_overlong_slug.py` FAILED (overlong title; trailing-dash case). Mutation is caught. Temp copy removed.

## Findings
1. (minor, test gap) No test covers "notice hides on the next fitting title". I checked it by hand in a browser (hidden after "Short"), but nothing guards it. Add a UI test: long title, then short title, assert `#new-doc-notice` has class `hidden`.
2. (minor) A failed create (`!res.ok`) leaves the old notice on screen, because `showSlugNotice` runs only on success. The notice then refers to an earlier thread beside a new error message. Hide the notice at the start of the submit handler, next to where `new-doc-error` is hidden.

Both are small. Neither breaks an acceptance criterion.

Verdict: CHANGES REQUESTED
