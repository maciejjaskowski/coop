# Code review, round 2: i18n-language-switcher (commit b392506)

Backend suite: 359 passed, 1 skipped.

Round 1 findings:
1. FIXED. CSS uses `var(--touch-target-phone)` and new `var(--touch-target-compact)`. The `@media (max-width: 768px)` literal follows the existing `.resolve-toggle` rule; acceptable.
2. FIXED. `CONTEXT.md` has **Language switcher**.
3. Colour literals: accepted (same as existing rules).

Checks that pass:
- `datumKey()` adds `uiLanguage()`. It is cheap (one `localStorage` read, or the cached `chosenLanguage`). Correct: a language switch rebuilds each section.
- `MIN_READABLE_BAR_TITLE_WIDTH_PX` is a named constant (test file).
- No new comments except the version-history block. Switcher text uses `textContent` (ADR 0051 safe).
- Docs in sync (`CONTEXT.md`, `agents/ui-inventory.md`). Test file name carries ADR 0054.
- `tasks/prioritized.csv`: against the merged upgrade parent (ad561c1), the only change is the removed task row. Correct.
- No forbidden files in the diff.
- Template version 76 is max+1 over the merged parent (v75), changelog oldest-first.

## Findings
1. (blocking) Branch is behind `upgrade`. `upgrade` (a0e74e1) is now at template version 78 (v76 and v77 are used by other tasks). This branch also uses v76: a merge gives a version clash and a wrong changelog order. Merge `upgrade` again, set the version to 79, and put the changelog text in a v79 entry after v78. Re-check `tasks/prioritized.csv` after the merge: only the `i18n-language-switcher` row may be absent versus `upgrade`.

Verdict: CHANGES REQUESTED
