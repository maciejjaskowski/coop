# Code review 1: investigate-covered-controls-in-tab-walk (commit 878f544)

Checked against `agents/REVIEW_CODE.md`.

- Comments in code: none. OK.
- Magic constants: named: `MAX_TAB_STOPS = 120`, `SETTLE_MS`, `VIEWPORTS` (375x800, 768x800, 1280x720 as tuples in one named list), `STICKY_BARS`, `ACTION_BUTTON_ID`, `WALK_KEYS`, `SHARED_NOTE_TEXT`, `SECTION_TITLES`. Residual literals: `.slice(0, 40)` in `FOCUSED_COVERAGE_JS` (label length), the `20` in `"<p>filler</p>" * 20` fixture size (`SECTION_BODY_HTML` is named, but the count is inline), and the literals `"add-column-left"`/`"add-column-right"` in the assertion (the `looks-good` id has a constant, these two do not). Name them (`LABEL_MAX_CHARS`, `FILLER_PARAGRAPHS`, `ADD_COLUMN_LEFT_ID`, `ADD_COLUMN_RIGHT_ID`). The 120 stops and the viewport sizes are named; `24` does not appear in this change.
- Design: the page created by `browser.new_page(...)` is never closed (the shared `page` fixture is not used because of the viewport parameter). Close it or use a context. Minor.
- Test name carries the ADR suffix `_adr_none` and the file has no ADR number: acceptable for `adr: []` (same as `test_wide_screen_utilization.py`).
- Sensitivity: only Shift+Tab cases fail without `scroll-padding-top` (mutation run); the Tab cases are dead weight as guards. See review-feature-1.md.
- `agents/coop-api.md` in sync: yes, no API change.
- `agents/architecture.md` flags in sync: yes, no change. `agents/ui-inventory.md` already describes `scroll-padding-top` at lines 327 and 741-750 and still matches `_template/doc.html:641`. Optionally add a pointer to the new guard test there.

Verdict: CHANGES REQUESTED
