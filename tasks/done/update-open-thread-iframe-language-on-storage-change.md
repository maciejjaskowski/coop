---
ui_principle: View Utilization
adr: []
findings: []
severity: low
priority: P2
---

# Update the open thread iframe language on storage change

## Problem
After a language switch on the index page, an open thread in the right-hand iframe keeps its old language until it reloads. The slug-shortened notice that is already shown also stays in the old language.

## Evidence
- Review of index-phone-and-i18n-polish (feature and UI), nit on language switcher.

## Acceptance criteria
- [ ] `_template/doc.html` has a `storage` event listener for `interactive-doc-lang` that redraws the page in the new language.
- [ ] The slug-shortened notice that is shown follows the switch.
- [ ] UI test: switch the language on the index page with a thread open; the iframe text changes without reload.

## Test plan
- Run the affected test file alone; backend `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`.

## Implementation
- `_template/doc.html` (template v127; the merge agent may renumber): a `storage` listener on `interactive-doc-lang` calls the new `redrawInUiLanguage()`, which `setUiLanguage()` also uses. It ignores other keys, removals and the language already shown.
- `index.html`: `setPageLanguage()` redraws the shown slug notice (`shownSlugNotice`), so the notice follows the switch.
- `agents/ui-inventory.md` updated.
- Tests: new `tests/ui/test_0054_open_thread_follows_index_language.py` (2 tests, pass; both fail without the change). Switch on the index page with a thread open: iframe switcher label changes, no reload; notice text changes.
- No markup change, so no screenshots.
- Open questions: none. Limitation: the iframe does not push a change back to the index page (not required).

## Review
- Round 1: feature APPROVED; UI APPROVED; code CHANGES REQUESTED (test nits only).
- Rework (b0770c9) fixed the test nits; code round 2 APPROVED.
- Outcome: merged into upgrade; template versions renumbered to v127 (language storage event) and v128 (popover clamp). Reports: tasks/done/ui-lang-and-popover-clamp/reviews/.
