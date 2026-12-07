---
ui_principle: Consistency
adr: [adr/0054-full-i18n-message-catalog.md]
findings: []
severity: low
priority: P2
---

# Rename the tMarkup helper to match tHtml

## Problem
The helper `tMarkup` sits beside `tHtml` but its name does not say it fills HTML placeholders. Naming nit from the UI review of task i18n-move-dynamic-strings.

## Acceptance criteria
- [ ] The helper has one name that follows the naming of `t` and `tHtml`; docs, tests and `tests/test_0054_catalog_keys.py` use it.

## Test plan
- Backend: the static tests pass; UI: `tests/ui/test_0054_dynamic_strings.py` passes.

## Implementation
- Renamed the helper `tMarkup` to `tHtmlParams` in `_template/doc.html` (definition and all uses), `tests/test_0054_catalog_keys.py` (regex), `tests/ui/test_0054_dynamic_strings.py` (also three test names), `agents/dev-practices.md` and `agents/ui-inventory.md` (with a note that the old name was `tMarkup`). Template version 118 to 119 with a history entry. Files under `tasks/done/` keep the old name on purpose (history).
- Tests: backend `-p no:tach --ignore=tests/ui` 629 passed; `tests/ui/test_0054_dynamic_strings.py` 26 passed. Mutation check (definition renamed back to `tMarkup`) on a `git archive` copy, twice: 3 tests of the UI file fail.
- Open question: the name `tHtmlParams` was chosen by the implementer; `tHtmlWith` is an alternative.
- Limit: template version 119 may collide with another task; the merge agent renumbers.

## Review
- Round 1: feature APPROVED; UI APPROVED; code CHANGES REQUESTED.
- Rework (commit "task: sensitive-store-and-test-naming rework round 1") fixed the code findings; code round 2 APPROVED.
- Outcome: merged into upgrade. Template v130 (tMarkup renamed to tHtmlParams). Reports: tasks/done/sensitive-store-and-test-naming/reviews/.
