---
ui_principle: Consistency
adr: [adr/0054-full-i18n-message-catalog.md]
findings: []
severity: low
---

# Localize the shared-note section title

## Problem
The shared-note section title "Notatka wspólna" is the backend constant `SHARED_NOTE_SECTION_TITLE` (`src/interactive_docs/storage.py`, about line 740). It shows in Polish when the UI language is `en`.

## Evidence
- Feature and UI review of i18n-move-static-chrome-strings (non-blocking).

## Acceptance criteria
- [x] The shared-note section title follows the UI language (client side by key, or server side per `i18n-server-rendered-strings`).
- [x] An existing doc with the stored Polish title is still found and shown in the chosen language.
- [x] A test covers `en` and `pl`.

## Test plan
- UI test: with language `en`, the shared-note section shows the English title; with `pl`, the Polish title.

## Notes
- Check overlap with `i18n-server-rendered-strings` before starting.

## Implementation
- Client side by key (the backend title constant and stored docs stay unchanged, so existing docs with the stored Polish title still work).
- `_template/doc.html` v113 (renumbered from 109 after merging upgrade at v112): new catalog key `shared_note.section_title` (en "Shared note", pl "Notatka wspólna") and `sectionTitle(section)`. It returns the key text for the section with id `notatka-wspolna`, else the stored title. Used in view and edit mode of the shared note section, the contents list, the section select, the thread bar, evidence links and the resolve error.
- `agents/ui-inventory.md` updated. No CONTEXT.md or architecture.md change needed. No overlap found with `i18n-server-rendered-strings` (the server still stores the Polish title).
- Tests: `tests/ui/test_0054_shared_note_section_title.py` (5 tests: stored title is Polish, en, pl, switch without reload, edit mode). Result: 5 passed. Mutation check (`sectionTitle` returns the stored title): 3 failed (en cases), pl cases pass as expected. Also passed: `test_0054_message_catalog.py` (10), `test_0056_hand_over_thread_to_a_fresh_agent.py` (17), backend 501, scripts 149, scripts/bridges 110, `tach check` clean.
- Screenshots: `tasks/review/localize-shared-note-section-title/screenshots/` (en and pl at 1440 and 375).
- Limitations: the server-rendered starter title in new docs stays Polish in storage (API consumers and agents read "Notatka wspólna" in `state.json`). Template version 108 may clash with other tasks; the merge agent renumbers.

### Rework round 1
- `localizedSectionTitle(sectionId, storedTitle)` localizes only when the id is `notatka-wspolna` and the stored title equals the named constant `SHARED_NOTE_DEFAULT_TITLE`; a custom stored title is shown as written. `sectionTitle(section)` calls it. History search hits (`searchMatchHtml`) map by `m.section_id` through it. Template is v113 (merged `upgrade` at v112; header, history entry, `agents/ui-inventory.md` renumbered).
- Tests: `tests/ui/test_0054_shared_note_section_title.py` now has 19 tests (en and pl): section, contents entry, custom title, contents select option, thread bar, evidence link, resolve error, history search hit (default and custom title).
- Runs: that file 19 passed; `test_0054_message_catalog.py` 10; `test_0056_hand_over_thread_to_a_fresh_agent.py` 17; `test_0050_history_search.py` 9; backend 501; scripts 149; scripts/bridges 110; `tach check` clean.
- Mutation proof (`git archive` copy under a unique dir in $TMPDIR, each mutant run twice, all killed):

| Mutant | Run 1 | Run 2 |
|---|---|---|
| thread bar uses `section.title` | 1 failed | 1 failed |
| select option uses `s.title` | 1 failed | 1 failed |
| evidence link uses `target.title` | 1 failed | 1 failed |
| resolve error uses `section.title` | 1 failed | 1 failed |
| search match uses `m.section_title` | 1 failed | 1 failed |
| helper ignores custom title | 4 failed | 4 failed |
| helper returns stored title | 8 failed | 8 failed |
| wrong catalog key (`shared_note.hint`) | 14 failed | 14 failed |

### Rework round 2
- Added `test_history_search_hit_escapes_the_section_title_adr_0054` (hostile title `<img src=x onerror=alert(1)>` in a search hit: no `img` element, text shown literally). `agents/ui-inventory.md` now lists history search hits for `shared_note.section_title`.
- Mutation (`git archive` copy, `escapeHtml` removed around `localizedSectionTitle(...)` in `searchMatchHtml`): new test failed in run 1 and run 2 (killed).
- Runs: UI file 20 passed; backend and `tach check` see report.

## Review
Merged at template v113 (branch claimed v109; `upgrade` was at v112). Reports: `tasks/done/localize-shared-note-section-title/reviews/`. Screenshots: `tasks/done/localize-shared-note-section-title/` (`screenshots-ui1`, `screenshots-ui2`, implementer shots).

- Round 1 (48c3f59): feature, code and UI CHANGES REQUESTED.
  - History search hits (`searchMatchHtml`) still showed the stored Polish title in English.
  - The helper replaced a custom title of the shared note section.
  - Tests missing for thread bar, select option, evidence link and resolve error.
- Round 2 (0e1156e): feature APPROVED, UI APPROVED, code CHANGES REQUESTED.
  - Code: no test locked escaping of the title in a search hit (mutant survived).
  - Code, non-blocking: `agents/ui-inventory.md` did not list history search hits.
- Round 3 (a2b0c66): feature, code and UI APPROVED. Escape test added and mutant killed twice; inventory updated.
- Non-blocking, pre-existing, filed as follow-up `tasks/todo/fix-narrow-width-small-targets-and-thread-bar-label-truncation.md`: evidence link is 24 px and contents select 29 px high at 768 px and below; thread-bar label gets an ellipsis at 375 px.
- Outcome: merged.
