# Code review, round 1: i18n-language-switcher (commit 9b07682)

Checked against `agents/REVIEW_CODE.md`. The UI file passed (12). The backend suite was not rerun (UI-only change).

OK:
- No new code comments except the version-history block that every template version adds (existing convention).
- ADR 0051: switcher text is set with `textContent`; no new `innerHTML` with unescaped data.
- Test file `test_0054_language_switcher.py` carries the ADR number and name. Test constants are named.
- ADR 0054 is unchanged and consistent with the code (storage, then `navigator.language`, then English).
- Storage key reuses `UI_LANGUAGE_KEY`.
- `agents/ui-inventory.md` is in sync.

## Findings
1. (low-medium) New CSS repeats the magic values `44px`, `24px` and `768px` as literals in `.language-option`, although `:root { --touch-target-phone: 44px; }` exists and the Send button uses it. Use `var(--touch-target-phone)` for the phone size. The `.resolve-toggle` rule has the same literal, so a shared class for the touch-target rule would also help.
2. (low) `CONTEXT.md` has **UI language** and **Message catalog** but no term for the new control. Add **Language switcher** (what it is, that it writes the **UI language** choice) and use that name in code and docs.
3. (low) Colours `#4f46e5`, `#475569`, `#e2e8f0` are repeated as literals in the new rules. Existing rules do the same, so this is for consistency only.

Verdict: CHANGES REQUESTED
