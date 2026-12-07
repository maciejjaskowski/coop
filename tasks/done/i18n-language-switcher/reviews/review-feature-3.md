# Feature review, round 3: i18n-language-switcher (6088aec on b392506)

## Round 2 blocking item
- Header row regression (`test_empty_default_sections_start_collapsed_and_first_real_section_is_near_top`, 421 > 400): FIXED. `xl:flex-nowrap` on the header row, search box `xl:w-auto xl:min-w-[8rem] xl:flex-1`; the 400 px limit is unchanged. UI review 3 measured a 39 px one-line header at 1280.

## Acceptance criteria
- Switcher visible (`pl`, `en`): MET.
- Change applies without reload: MET (test passes; window marker survives).
- `localStorage["interactive-doc-lang"]` written, survives reload: MET.
- UI principles (tap target 44 px at <=768, keyboard Tab+Enter at 375/1440) and entry in `agents/ui-inventory.md`: MET.

## Runs (sandbox off)
- `tests/ui/test_0054_language_switcher.py`: 14 passed (first run).
- Backend `--ignore=tests/ui`: 361 passed. `scripts`: 87 passed.
- Not re-run by me: the sticky-header file (the dev report and UI review 3 cover it; the fix is CSS only).

## Notes (non-blocking)
- `upgrade` is now at template v81. A trial merge conflicts only in `_template/doc.html` on the version line and the changelog tail. The merge agent renumbers (v82) as planned.
- Known: long unbroken title pushes the switcher at xl; 30 px search box; pl strings in en mode (later i18n tasks).

Verdict: APPROVED
