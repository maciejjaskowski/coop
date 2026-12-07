# Code review 2: escape-section-tab-title-and-ids (rework 4bc4ecc)

Verdict: APPROVED

## Round 1 findings
1. Target-id sites: fixed. Comment textarea `data-compose-for`, history checkbox (`toggleHistoryPick(this.dataset.targetId, ...)`) and the compare button now read escaped `data-target-id`. A grep for `${s.id}`, `${target.id}`, `${targetId}`, `${sectionId}`, `${a.id}`, `${s.title}` outside `escapeHtml(` finds nothing.
2. `s.title` in both section summaries, the tag editor `value=` and `data-content-key` are escaped. `contentKeyOf` returns a hash, so it is safe either way.
3. One attribute name per concept: `data-section-id`, `data-target-id`, `data-action-id`; the old `*-target-id` and `*-section-id` variants are gone. `dragHandleHtml` is used 4 times and `actionIdsAttrs` replaces the repeated pairs.
4. The tab button uses `data-tab-section-id` plus `data-tab-id`, so it no longer shares `data-section-id` with the article. ADR and `agents/ui-inventory.md` name the new attributes.
5. Tests select with `[data-tab-id]`; literals are named constants (`TOC_LINK`, `ACTIVE_TAB_CLASS`, `PANE_TEXT`, `NEW_ACTION_BUTTON`, and others). Coverage now includes the action form, comment field and history.

## Judgement calls
- `DRAG_HANDLE_TONES` is a sensible constant: two named class sets (shared note, plain section) used 2 times each, no magic strings left at call sites.
- The note drag handle (line ~1311) staying inline is acceptable. It carries `note:${note.id}`, a server-generated id, which is tracked in the new task `tasks/todo/escape-server-generated-ids-in-onclick.md`. Fold it into `dragHandleHtml` when that task runs.
- Template stays v61. `tests/test_template_version_tagging.py`: 4 passed.
- The ADR bullet is updated to match the code and the leftover list names only server-generated ids.

## Non-blocking follow-up
- `_template/doc.html` line ~2036 `tagChipsOrPending`: `${t}` in the section header tag chip is not escaped. Tags are user input via `/api/tags`. The TOC chip at line ~3594 already uses `escapeHtml(t)`. Same class as this task, but not in its criteria. Add it to the follow-up task `escape-server-generated-ids-in-onclick` or a new one.
- No code comments or magic constants were added.
