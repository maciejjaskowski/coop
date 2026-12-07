---
ui_principle: Consistency
adr: [adr/0054-full-i18n-message-catalog.md]
findings: []
severity: low
---

# Localize the status and silent chip labels

## Problem
In `pl`, the status chips ("Finished", "Queued") and the silent chip ("agent silent for 10 min") stay in English. `IMPLEMENTATION_STATUS` labels and `silentText` are not in the message catalog.

## Evidence
UI review 1 of soften-wrapped-chip-radius-in-contents-panel, finding 2: `tasks/done/soften-wrapped-chip-radius-in-contents-panel/reviews/review-ui-1.md`.

## Acceptance criteria
- [ ] The status labels and the silent text come from `MESSAGE_CATALOGS` (en and pl).
- [ ] A language switch redraws the chips.
- [ ] The template version and the changelog are bumped.

## Test plan
- UI test in pl and en: chip text in the contents panel and in the section header matches the catalog.

## Notes
- Non-blocking follow-up from the batch 20 merge reviews.

## Implementation
- Already done by earlier i18n work (ADR 0054): `IMPLEMENTATION_STATUS` labels use `labelKey` (`implementation.*`) and `silentText` / the silent badge use `agent.silent*` keys, all in `MESSAGE_CATALOGS` (en and pl). A language switch already redraws the chips. No template change, so no template version or changelog bump (acceptance criterion 3 is not applicable).
- Added `tests/ui/test_0054_status_and_silent_chip_labels.py` (14 tests): queued and finished chips in the contents panel and the section header in en and pl; silent chips in both places in en and pl; redraw on a language switch for status and silent chips; screenshots en and pl at 1440 and 375.
- Tests run: the new file, 14 passed. `.venv/bin/tach check` passed. Mutation check on a `git archive` copy (pl `implementation.finished` reverted, pl `agent.silent_badge` reverted, contents-panel chip label made untranslated), each run twice: all failed as expected. Backend suites not run (no backend change).
- Screenshots: `tasks/review/localize-status-and-silent-chip-labels/screenshots/chips-{en,pl}-{1440,375}.png`.
- Limits: the test comment box placeholder is localized, so tests wait on `details[data-collapse-id]` instead of the comment box.

## Review
- Rounds: 1. Feature, code and UI reviews all APPROVED in round 1 (reports in `tasks/done/localize-status-and-silent-chip-labels/reviews/`).
- Findings (all non-blocking, no rework): silent chip contrast about 4.4:1 (existing, not caused by this task); no test for the `not_started` chip and the non-silent `in_progress` chip; `test_chip_screenshots_adr_0054` has no assertion.
- Outcome: merged. Follow-ups filed in `tasks/todo/`.
