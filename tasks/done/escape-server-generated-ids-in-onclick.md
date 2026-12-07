---
ui_principle: No surprises
adr: [adr/0051-sanitize-rendered-markdown.md]
findings: []
severity: low
---

# Escape server-generated ids in inline handlers

## Problem
Entry, note, task and pending-comment ids are still interpolated into inline `onclick` strings in `_template/doc.html`: `retryPendingNow` and `copyPendingText` (pending comment entries), `editNote`, `deleteNote` and `submitNoteEdit`, `completeTask`, and the `data-task-id` attribute. The server generates these ids, so they are not attacker controlled today. A hand-edited `state.json` or a future id format would open the same hole that task `escape-section-tab-title-and-ids` closed for section, tab, target and action ids.

## Acceptance criteria
- [ ] No entry, note, task or pending-comment id is placed inside an inline handler string; ids ride in escaped `data-` attributes and handlers read `this.dataset`.
- [ ] Attributes that carry these ids are escaped with `escapeHtml`.
- [ ] A UI test with hostile ids in a seeded `state.json` and `notes.json` sets no window flag and the controls still work.
- [ ] Normal behaviour is unchanged.

## Test plan
- UI suite (`tests/ui`): seed hostile entry, note and task ids; exercise retry, copy, edit, delete and done; assert no flag is set. Show the test fails against the old `doc.html`.

## Notes
- Follows ADR 0051 and reuses the pattern from `escape-section-tab-title-and-ids` (escaped `data-` attribute plus `this.dataset`).

## Implementation
Template version 64. In `_template/doc.html`:
- `pendingStatusHtml()`: "retry now" and "copy text" carry `data-pending-id="${escapeHtml(entry.id)}"`; the handlers get `this.dataset.pendingId`.
- `noteSectionHtml()` and `noteEditSectionHtml()`: `data-section-id="note:${escapeHtml(note.id)}"`; Edit and Delete buttons and the edit form carry escaped `data-note-id` and pass `this.dataset.noteId`. The note drag handle now comes from `dragHandleHtml("note:" + note.id, DRAG_HANDLE_TONES.plain)`, so it uses `this.dataset.sectionId` as section handles do.
- `taskRowHtml()`: row and "done" button carry escaped `data-task-id`; the button passes `this.dataset.taskId`.
- No entry, note, task or pending id is left in an inline handler string.

Docs: ADR 0051 amendment bullet (open note removed, status stays Proposed), `agents/ui-inventory.md` (pending, note and task entries), template changelog entry v62.

Tests: `tests/ui/test_0051_server_generated_ids_in_handlers.py` (3 tests). Hostile ids (quote, paren, `</>` and `<img onerror>`, no `/` so the REST paths still match) in `notes.json`, `tasks.json` and the localStorage outbox. Each test asserts no `window` flag is set, no injected `img[onerror]` exists, and the controls still work: note Edit, Save (notes.json updated) and Delete (notes.json empty); task done (tasks.json status `done`); copy text (clipboard stub gets the text) and retry now (comment lands in comments.jsonl). Run against the old `doc.html`: 3 failed. Run against the fix: 3 passed.

Screenshots: `screenshots/hostile-ids-375.png` and `hostile-ids-1440.png` (throwaway hub, hostile ids seeded, controls visible, no flag set).

Open questions: none. Known limitation: hostile ids that contain `/` cannot reach the REST routes (path routing), so the tests avoid `/`; the escaping itself does not depend on it.
