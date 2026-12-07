---
ui_principle: Consistency
adr: [adr/0054-full-i18n-message-catalog.md]
findings: []
severity: low
priority: P1
---

# Fix the Polish inflection in the history heading

## Problem
The Polish heading reads "Zmiany od Wersja 1 do Bieżąca". The version name after "od" must be in the genitive ("od wersji 1"). Found in the UI review of task i18n-move-dynamic-strings (ADR 0054).

## Acceptance criteria
- [ ] The Polish heading uses correct case for the version name and for "current"; the English heading is unchanged.

## Test plan
- UI: open the history heading in pl and en and compare the text.

## Implementation
- Template v118. New catalog keys `history.range_version_number` and `history.range_version_current` (en and pl); new `versionRangeLabel()` feeds `history.changes_from_to` in `historyDiffHtml` and `changeDiffHtml`. Polish: "Zmiany od wersji 1 do bieżącej", "od wersji 1 do wersji 2". English heading and the version list labels (`history.version_*`) are unchanged.
- `agents/ui-inventory.md` lists the new keys.
- Tests: `tests/ui/test_0054_dynamic_strings.py` (updated one assertion, 3 new tests; whole file 29 passed). Mutation: using `versionLabel` for the older version in a `git archive` copy fails 2 tests.
- Screenshots: `screenshots/history-heading-pl.png`, `history-heading-en.png`.
- Open questions: none. Limit: other Polish phrases that embed a version name (none found) would need their own case forms.

## Review
Round 1: feature APPROVED, code APPROVED, UI APPROVED (batch `index-phone-and-i18n-polish`, 4 tasks). Reports in `tasks/done/index-phone-and-i18n-polish/reviews/`.
Outcome: APPROVED in round 1. Non-blocking nits: the gear sits left of the links row; an open thread iframe keeps its old language until reload; entering the phone layout with no thread open and a stored collapse opens the list; the doc page keeps its own earlier language control that writes the same key; the gear is the emoji-style glyph on macOS; 3 of the 4 new resize tests also pass with the listener removed; the `max-[768px]` classes are repeated.
Merge: `upgrade` merged into the branch; CSV regenerated.
Follow-ups: update-open-thread-iframe-language-on-storage-change, strengthen-resize-tests-so-each-fails-without-the-listener, use-one-phone-breakpoint-constant-for-gear-and-language-option-sizes, replace-emoji-style-gear-glyph-with-svg.
