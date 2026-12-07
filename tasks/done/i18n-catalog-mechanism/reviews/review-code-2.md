# Review code 2: i18n-catalog-mechanism (commit c945272, rework of e13bd52)

Checked against `review-code-1.md` and `agents/REVIEW_CODE.md`.

## Findings from review 1
1. Stale wording: fixed. `rg` over the repo (without tasks and venv) finds no "full i18n planned". `agents/ui-inventory.md` (lines 380, 385) now names the message catalog, `t(key, params)`, English fallback, `pl` and `en`, and `uiLanguage()` vs `catalogLanguage()`. `adr/0017-optimistic-client-side-echo.md` line 50 and `agents/prd.md` line 477 only reword and point to ADR 0054. The decision in 0017 is unchanged.
2. Surviving mutant: killed. New test `test_plural_entry_without_needed_category_uses_other`. On a `git archive` temp copy with ` ?? entry.value[PLURAL_FALLBACK_CATEGORY]` removed: 1 failed, 9 passed. On the real tree: 10 passed.
3. `name in params`: fixed. `t()` now uses `Object.hasOwn(params, name)` (doc.html line 945), same as the rest of the code.
4. XSS note: done. `agents/dev-practices.md` has a "Message catalog" section: `t()` returns plain text; escape at `innerHTML` with `escapeHtml` (also params with user text), or use `textContent` or escaped `data-*` attributes (ADR 0051). It is accurate and matches ADR 0051.
5. Name shadowing: deferred to string-move tasks (non-blocking, as in review 1).

## Checks
- No comments added in the diff (template, tests). No new magic constants: the test uses the named constant `OTHER_ONLY_KEY`; the expected text "1 rzeczy" is a test literal like the others.
- Tests: `pytest -m ui tests/ui/test_0054_message_catalog.py`: 10 passed. Full suite: 328 passed, 1 skipped.
- Working tree clean except this review file (not committed).

Verdict: APPROVED
