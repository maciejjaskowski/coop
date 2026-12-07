# Code review 1: escape-server-generated-ids-in-onclick (HEAD 76fb67f)

Verdict: APPROVED (two low, optional findings)

## Checked
- Handlers: pending retry/copy, editNote, deleteNote, submitNoteEdit, completeTask all read `this.dataset.*`. No id left in an inline handler string (grep of on*= with interpolated ids: none unescaped).
- Naming: data-pending-id, data-note-id, data-task-id match the data-section-id / data-target-id / data-tab-id pattern. All attributes use escapeHtml.
- Reuse: note drag handle now uses dragHandleHtml + DRAG_HANDLE_TONES.plain (removes the last raw `note:${id}` in ondragstart). No duplicated helper. No dead code, no code comments added (template changelog is the existing header convention).
- Delegation: per-element onclick, same as v61 pattern; consistent.
- ADR 0051: amendment accurate (handler list, attrs, v62, open note removed, tag chips still open); status unchanged.
- ui-inventory: pending, note, task entries added.
- Template header v62 and changelog present.
- Tests: backend 308 passed, 1 skipped. New UI file 3/3 passed in 3 runs (10.7s, 13.2s, 15.9s). With the old doc.html swapped in: 3 failed for the right reason (window.__pwn_note_id / __pwn_task_id == 2, img[onerror] count 2). doc.html restored afterwards.

## Findings (ranked)
1. LOW: `assert_nothing_executed` uses a fixed `wait_for_timeout(SETTLE_MS=500)`, called twice in the note and pending tests (about 1s of dead time per test). Same pattern exists in the other 0051 files, so it is consistent, but a fixed sleep is weak. The negative assert after the real controls already worked is sufficient proof; consider dropping the sleep or waiting for a render signal.
2. LOW: `viewport`/`slug` fixtures, `doc_file`, `open_doc`, `seed_*` and SETTLE_MS/FLAGS constants repeat across the four 0051 UI files. Not cheap to share inside this task; defer to existing task `share-ui-test-seeding-helpers`. No action here.

## Notes (not findings)
- Untracked review-ui-* screenshots under this task's screenshots/ come from the UI reviewer, not from the implementation.
- Template version 62 collision at merge expected.
