---
ui_principle: Consistency
adr: [adr/0054-full-i18n-message-catalog.md]
findings: []
severity: medium
---

# Language switcher in the UI with persistence

## Problem
The user cannot change the UI language. Part 2 of 7 of the former `full-i18n`. Source: product owner decision of 2026-12-06 (`agents/prd.md` 4.5). Languages: `pl` and `en` only (ADR 0054).

## Acceptance criteria
- [ ] A language switcher is visible in the UI (`pl` and `en`).
- [ ] A change applies without a reload.
- [ ] The choice is written to `localStorage["interactive-doc-lang"]` and survives a reload.
- [ ] The switcher follows the UI principles (tap target, keyboard access) and is listed in `agents/ui-inventory.md`.

## Test plan
- UI: switch to Polish, check that the switcher state changes; reload and check persistence.
- UI: keyboard-only switch at 375 and 1440 px.

## Notes
- Depends on `i18n-catalog-mechanism`.
- Split from the former `full-i18n` task.

## Implementation

What changed (template version 76, `_template/doc.html`, UI only):
- `#language-switcher`, a `role="group"` in the page header row next to the status text, with one toggle button per `MESSAGE_CATALOGS` language (`Polski`, `English`). The active one has `aria-pressed="true"`. It is not in the sticky thread bar, so a long title keeps its width at 375 px (round 1 UI finding: the bar title shrank to "A f...").
- `renderLanguageSwitcher()` updates the buttons in place (focus stays on the pressed button), sets the group label from the catalog and sets `<html lang>`.
- `setUiLanguage()` keeps the choice in memory (`chosenLanguage`), writes `localStorage["interactive-doc-lang"]` (a storage failure is logged, the switch still applies), then redraws the switcher, `updateOfflineBanner()` and `render(lastState)`. No reload.
- `datumKey()` now folds in `uiLanguage()`. Without it `render()` kept every section's cached DOM, so a comment already on the page kept its old time format after a switch (found by the round 1 mutation finding).
- New catalog keys: `language.switcher`, `language.name.en`, `language.name.pl`.
- CSS uses `--touch-target-phone` (44 px at 768 px and below) and a new `--touch-target-compact` (24 px above); 2px `:focus-visible` outline.
- `CONTEXT.md` has the term **Language switcher**. `agents/ui-inventory.md` section 3 lists the switcher.
- No ADR change.

Tests (`tests/ui/test_0054_language_switcher.py`, 14 tests, ADR 0054): both languages listed; browser language marks the active button; switch without reload and storage write; survives reload; switch back; `formatCommentTime` through `Intl`; the visible `<time>` of an older comment already on the page changes at once after a switch; storage failure still switches; long title keeps a bar title width of at least `MIN_READABLE_BAR_TITLE_WIDTH_PX` at 375 px; touch target and no overflow at 375, 768 and 1440 px; keyboard-only Tab then Enter with visible focus at 375 and 1440 px.
- Mutation checks: dropping `render(lastState)` in `setUiLanguage()` now fails the older-comment test; dropping `uiLanguage()` from `datumKey()` fails it; the previous bar placement (commit 9b07682) fails the long-title test (bar title 34 px).
- UI file: 14 passed. Backend: `.venv/bin/python -m pytest -q -p no:tach` 359 passed, 1 skipped.

Screenshots (`tasks/review/i18n-language-switcher/screenshots/`), long title "A fairly long thread title for review purposes": `before-{375,768,1280,1440}.png`, `after-{375,768,1280,1440}-{en,pl}.png`.

Rework 3 (feature review 2 regression): the page header row no longer wraps from the xl breakpoint (`xl:flex-nowrap`; the search box gets `xl:w-auto xl:min-w-[8rem] xl:flex-1` and shrinks from 320 to 215 px at 1280). The header is one line, 39 px high, and the first real section sits near the top again, so `test_empty_default_sections_start_collapsed_and_first_real_section_is_near_top` passes with the 400 px limit unchanged. Merged `upgrade` (v78); this task is template v79. At 375 px the header is 139 px high with no horizontal scroll. Screenshots: `screenshots/rework3-header-after-1280.png`, `screenshots/rework3-header-after-375.png`.

## Review
Round 1: CHANGES REQUESTED. Round 2: CHANGES REQUESTED (header wrap regression, fixed by rework 3). Round 3: feature APPROVED, code APPROVED, UI APPROVED (`review-feature-3.md`, `review-code-3.md`, `review-ui-3.md`). Reports of all rounds in `tasks/done/i18n-language-switcher/reviews/`; screenshots in `tasks/done/i18n-language-switcher/screenshots/`.
Evidence: UI file `tests/ui/test_0054_language_switcher.py` passed; backend suite passed; template renumbered to v83 on merge.
Non-blocking notes: the 30 px search box is below the touch target (follow-up exists); a long unbroken title pushes the switcher off at xl (appended to `fix-long-title-overflow-and-doc-list-clipping`); pl strings still show in en mode (the i18n chain handles it).
