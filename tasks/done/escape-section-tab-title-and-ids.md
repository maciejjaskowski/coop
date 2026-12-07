---
ui_principle: Safe rendering
adr: [adr/0051-sanitize-rendered-markdown.md]
findings: []
severity: medium
---

# Escape section tab titles and ids in the section tab bar

## Problem
The section tab button in `_template/doc.html` renders `${t.title}` without escaping, and section and tab ids are put into `onclick="...'${s.id}','${t.id}'"` strings (around lines 1868, 1524 and 3030). A tab title or id with quotes or markup can run script. ADR 0051 sanitizes rendered markdown only; this sink does not use `renderMarkdown`.

## Evidence
- Seen by the feature reviewer of `sanitize-rendered-markdown` (note 1).

## Acceptance criteria
- [ ] Tab titles are escaped with `escapeHtml` wherever they are put into HTML.
- [ ] Section and tab ids never end up inside an inline `onclick` string (use `data-` attributes and one delegated handler, or validate ids against a strict pattern at the API).
- [ ] A tab title such as `<img src=x onerror=...>` or `');alert(1);//` does not run script and shows as text.
- [ ] Normal titles render as before.

## Test plan
- UI suite (`tests/ui`): create a tab with a hostile title and a hostile id; assert no window flag is set and the title shows as text.
- Backend suite: if ids are validated in the API, a test for the rejected id.

## Notes
- Same class of hole as ADR 0051 closes for markdown. Update the ADR 0051 'not sanitized and still open' list when this is done.

## Implementation
Template version 61. In `_template/doc.html`:
- Tab button title goes through `escapeHtml()`. Section and tab ids ride in escaped `data-section-id` / `data-tab-id`; `selectSectionTab` is called with `this.dataset` values.
- The same fix applies to every other inline handler that carries a section, tab, target or action id, including the action-form `oninput` and the history pick `onchange`. One attribute name per concept: `data-section-id`, `data-target-id`, `data-action-id`; the tab button uses `data-tab-section-id` so the article's `data-section-id` lookups stay unambiguous. The drag handle (`dragHandleHtml`) and the target/action id pair (`actionIdsAttrs`) are helpers. Escaped as well: `data-compose-for`, action preview id, section titles in the header, tag editor value, `data-content-key`, action labels.
- Rework round 1: closed the target-id sites the reviewers found; the new test `test_hostile_section_id_in_comment_action_and_history_controls` types into the comment and action form and toggles a history pick, and fails against d2f7286.
- UI tests: `tests/ui/test_0051_section_tab_titles_and_ids.py` (hostile titles, hostile tab ids, hostile section id, normal titles). With the old `doc.html` swapped in, at least 3 of 5 fail (the normal-titles test passes, as it should).
- Docs: ADR 0051 amendment bullet (open note removed), `agents/ui-inventory.md`, template changelog entry v61.
- Screenshots: `tasks/review/escape-section-tab-title-and-ids/screenshots/`.

### Open questions
- None.

### Known limitations
- Entry, note, task and pending-comment ids (server-generated) are still interpolated into `onclick` strings; follow-up task `escape-server-generated-ids-in-onclick`.
- The ids are not validated by the API; the fix is on the rendering side only.

## Review
- Feature: round 1 CHANGES REQUESTED, round 2 APPROVED (`tasks/done/escape-section-tab-title-and-ids/reviews/review-feature-1.md`, `review-feature-2.md`).
- Code: round 1 CHANGES REQUESTED, round 2 APPROVED (`reviews/review-code-1.md`, `reviews/review-code-2.md`).
- UI: round 1 APPROVED on 1657181 (`reviews/review-ui-1.md`).
- Screenshots (implementer's `hostile-tab-titles.png`, `second-tab-selected.png`; reviewer's `r1-*` at 375 and 1440 px) in `tasks/done/escape-section-tab-title-and-ids/`.
- Follow-ups: `escape-tag-chips-in-section-header` (live XSS found by the UI reviewer, severity high, first in `tasks/prioritized.csv`); `escape-server-generated-ids-in-onclick`.
