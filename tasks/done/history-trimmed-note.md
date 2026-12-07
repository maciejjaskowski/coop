---
ui_principle: Compression
adr: [adr/0050-history-search-and-version-diff.md]
findings: []
severity: medium
---

# Show a note in the history view when versions may have been removed

## Problem
`history.max_entries` defaults to 200 (task `set-default-history-limit-200`). Older versions are removed on the next write. ADR 0050 Consequences (line 24) says "The history view says when versions were removed". This is not true until this task lands. No trimmed-count is stored, and the UI does not know the limit.

## Acceptance criteria
- [ ] When a target's history entry count is at the limit, the history view says "older versions may have been removed". Below the limit, no note.
- [ ] The limit is exposed to the UI. Recommended: add a `max_entries` field to the `GET /api/history?section_id=` (version list) response. It is one small backend field, needs no new endpoint, and arrives with the data the view already loads. A separate config endpoint is the alternative. `0` (unlimited) never shows the note.
- [ ] The UI is in `_template/doc.html`. The version numbers shown stay `index + 1` of the kept list.
- [ ] `agents/coop-api.md` documents the new field.

## Test plan
- Backend: the history response holds `max_entries`; value follows config and env override.
- UI: with a target at the limit the note shows; below the limit it does not; with `max_entries` 0 it does not. Screenshots of both states.

## Notes
- Split from `set-default-history-limit-200` (criterion 4).
- Do not edit ADR 0050 text for this: it is accepted. The code makes the Consequences line true.

## Implementation
- Backend: `GET /api/history?section_id=` returns `max_entries` (`history.max_entries`, 0 = unlimited) next to `versions` (`HistoryListResponse` in `models.py`, `history.py`).
- UI (`_template/doc.html`, v67): `loadHistoryLimit()` reads the limit once per page load, then re-renders every history view. `historyTrimmedNoteHtml()` shows "Older versions may have been removed." (`data-history-trimmed-note`) when `target.history.length >= max_entries` and `max_entries > 0`. Version numbers stay `index + 1`. The text is escaped with `escapeHtml`.
- Docs: `agents/coop-api.md`, `agents/ui-inventory.md` section 7, `CONTEXT.md` History term, template changelog v67.
- Tests: `tests/test_0050_history_and_version_search.py` (2 new, fail without the field), `tests/ui/test_0050_history_trimmed_note.py` (limit reached shows note; below limit and unlimited hide it; at 1440 and 375; 6 cases, all fail without the template change).
- Screenshots (viewed): `tasks/review/history-trimmed-note/screenshots/` (`note-shown-1440.png`, `note-shown-375.png`, `note-hidden-1440.png`, `note-hidden-375.png`).
- Limitation: the note shows when the count equals the limit, so a target with exactly 200 versions that was never trimmed also shows "may have".

## Review
Round 1: feature reviewer APPROVED, code reviewer APPROVED, UI reviewer APPROVED. Reports in `tasks/done/history-trimmed-note/reviews/`; screenshots in `tasks/done/history-trimmed-note/screenshots/`.
- Template version: v67 (renumbered at merge; upgrade was at v66).
- Non-blocking nit from the code review (missing colon in `agents/coop-api.md`) fixed at merge. The other note (fetch inside a render function) is accepted.
