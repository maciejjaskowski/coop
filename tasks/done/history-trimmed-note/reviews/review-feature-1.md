# Feature review 1: history-trimmed-note (commit a1a4594)

Verdict: APPROVED

## Acceptance criteria
- Note shows at limit, hidden below: verified (UI tests, 1440 and 375).
- `max_entries` in `GET /api/history?section_id=`: verified; follows config (`history.max_entries`), env override test passes; 0 = unlimited hides the note (`limit > 0` guard).
- UI in `_template/doc.html` (v66), version numbers unchanged (`index + 1`), text escaped.
- `agents/coop-api.md` documents the field.

## Runs
- Full backend suite: all pass.
- `tests/ui/test_0050_history_trimmed_note.py`: 6 passed.
- `tests/ui/test_0050_history_search.py`: 9 passed (first run showed 1 teardown error from Playwright, not repeatable; rerun clean).
- Revert in temp copy (template, history.py, models.py at HEAD^): 6 UI tests fail; 2 new backend tests fail. Tests catch the change.

## Notes (non-blocking)
- Limit is fetched from the first history target's id once per page load; fine as the limit is global.
- Known limitation (stated in task): exactly-at-limit never-trimmed target also shows "may have".
