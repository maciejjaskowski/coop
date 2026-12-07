---
ui_principle: Consistency
adr: [adr/0054-full-i18n-message-catalog.md]
findings: []
severity: medium
priority: P1
---

# Add a language switcher to the list, archive and not-found pages

## Problem
A first-time visitor whose browser language is `en` cannot switch to Polish before opening a thread; the three server-rendered pages read the stored language but have no control. Found in feature review 1 and UI review 1 of i18n-server-rendered-strings.

## Decision (human, 2026-12-06)
The language is a global setting under a gear (settings) control, not a switcher per page. The gear is visible only on the index (list) page. The archive and not-found pages get no control; they read the stored language.

## Acceptance criteria
- [ ] The index page shows a gear control that opens a settings panel with the language choice (`pl`, `en`); it writes the same `localStorage` key as the doc page.
- [ ] The archive and not-found pages show no language control.
- [ ] A switch relabels the index page at once, and the stored language carries over to the doc, archive and not-found pages.
- [ ] The gear control: touch target at least 44 px at 768 px and below, focus visible, contrast at least 4.5:1, labels from the message catalog (en and pl).

## Test plan
- UI tests in `tests/ui/test_0054_server_rendered_pages.py`: the index gear switches the language and the choice carries over; the archive and not-found pages have no control.

## Implementation
- Follows the human decision in the task text (2026-12-06): ONE global language setting under a gear, on the index page only; archive and not-found get no control. No contradiction found between the task text and the instructions.
- Template v120 (history entry in `_template/doc.html`; `doc.html` behaviour is unchanged). `index.html`: gear button `#settings-toggle` (`aria-expanded`, `aria-controls`, name from `index.settings_title`) and the panel `#settings-panel` with `#language-switcher` (one `button.language-option` per catalog language, `aria-pressed`). A click calls `setPageLanguage()`: `writePageLanguage()`, `applyPageMessages()`, `renderLanguageSwitcher()`, `load()`; the list relabels at once without a reload. Escape closes the panel and returns focus to the gear.
- `_template/page-messages.js`: new `writePageLanguage()` and the `data-i18n-aria-label` binding. Catalogs `_template/messages/en.json` and `pl.json`: `index.settings_title`, `language.switcher`, `language.name.en`, `language.name.pl`.
- Touch target: 32 px at 769 px and wider, 44 px at 768 px and below (`max-[768px]`, the touch-target width, not the `max-md` layout breakpoint). Contrast checked by computed colours (>= 4.5:1). Focus ring: 2 px indigo outline on keyboard focus.
- Docs: `CONTEXT.md` (Language switcher), `agents/ui-inventory.md` (new section 1.1a).
- Tests: `tests/ui/test_0054_server_rendered_pages.py` (12 new, 28 passed in the file); also `test_0054_index_page_chrome.py` (3), `test_0054_show_error_when_a_shared_script_fails_to_load.py` (36), `test_landing_page_phone_width.py` (12) pass. Backend `-q -p no:tach --ignore=tests/ui`: 629 passed; `scripts/bridges`: 117 passed; `tach check` ok. `-q scripts`: 1 failure, `scripts/test_gen_prioritized_csv.py::test_repository_csv_rows_match_todo_files`, because `tasks/prioritized.csv` still lists the moved todo files (the orchestrator owns the CSV; I did not edit it). Mutation (the `writePageLanguage` call removed in a copy): 2 gear tests fail.
- Screenshots: `screenshots/index-*` at 1440, 768, 375 (closed, open en, open pl), `archive-no-control-pl.png`, `not-found-no-control-pl.png`.
- Open question: an open thread in the right-hand iframe keeps its language until it reloads (the doc page reads the key only at load). A `storage` event listener in `doc.html` would fix it; not done, to stay in scope.
- Limit: the slug-shortened notice that was already shown stays in the old language.

## Review
Round 1: feature APPROVED, code APPROVED, UI APPROVED (batch `index-phone-and-i18n-polish`, 4 tasks). Reports in `tasks/done/index-phone-and-i18n-polish/reviews/`.
Outcome: APPROVED in round 1. Non-blocking nits: the gear sits left of the links row; an open thread iframe keeps its old language until reload; entering the phone layout with no thread open and a stored collapse opens the list; the doc page keeps its own earlier language control that writes the same key; the gear is the emoji-style glyph on macOS; 3 of the 4 new resize tests also pass with the listener removed; the `max-[768px]` classes are repeated.
Merge: `upgrade` merged into the branch; CSV regenerated.
Follow-ups: update-open-thread-iframe-language-on-storage-change, strengthen-resize-tests-so-each-fails-without-the-listener, use-one-phone-breakpoint-constant-for-gear-and-language-option-sizes, replace-emoji-style-gear-glyph-with-svg.
