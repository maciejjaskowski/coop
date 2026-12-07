# Code review 1: escape-section-tab-title-and-ids (commit d2f7286)

Verdict: CHANGES REQUESTED

## Checked and fine
- Template version 61 header and changelog entry match. `tests/test_template_version_tagging.py` parses the number with a regex, so it follows v61 with no edit.
- ADR 0051: still Accepted, wording only. The "still open" note is removed and replaced by a bullet that names the remaining server-generated ids.
- `agents/ui-inventory.md` section 4.2 is in sync. `prioritized.csv` entry removed. Task file has an Implementation section.
- No code comments added. Tab bar, comment form, action buttons and form, history compare, change marker and close, tag editor, awaiting clear, contents link and drag handles all use the same pattern: escaped `data-*` attribute plus `this.dataset.x` in the handler. Style is consistent.

## Findings

1. Same hole left open in the same file (must fix).
   - `_template/doc.html` line 1640: `onchange="toggleHistoryPick('${target.id}', ${v.index})"`. A target id in an inline handler, next to the converted `compareWithCurrent` (line 1635). The task criterion says no section/tab/target ids in inline strings. Convert it.
   - Line 991: `data-compose-for="${target.id}"` is not escaped, on the same `<textarea>` line next to the converted form. Wrap with `escapeHtml`.

2. Section title is not escaped (decide, then fix or record).
   - Lines 2509 and 2521: `${s.title}` in the section `<summary>` is raw HTML. If the agent owns this HTML on purpose, say so in the ADR bullet. If not, use `escapeHtml(s.title)`. The ADR "Not covered" list names only entry, note, task and pending ids, so a reader will assume section titles are safe.
   - Tag editor (~line 2041): `value="${(tags || []).join(', ')}"` is not escaped. Tags are user input via `/api/tags`. Escape it.
   - Lines 2509/2521: `data-content-key="${contentKeyOf(s)}"` is not escaped. Check `contentKeyOf` output is safe, or escape.

3. Duplicated attribute reading is a candidate for a helper (should fix, minor).
   - Ten data attribute names are introduced: `data-submit-target-id`, `data-action-target-id`, `data-history-target-id`, `data-change-target-id`, `data-awaiting-target-id` all mean "target id"; `data-tag-section-id`, `data-drag-section-id`, `data-section-id`, `data-toc-id` mean "section id". Prefer one name per concept (`data-target-id`, `data-section-id`) read via `this.dataset.targetId` / `this.dataset.sectionId`.
   - The drag handle markup and `ondragstart` text is copied 4 times (shared note view, shared note edit, tabbed section, plain section). Use one `dragHandleHtml(sectionId, toneClass)` helper or one `onSectionDragStart(event)` function reading `event.currentTarget.dataset.sectionId`.
   - The `data-action-target-id` + `data-action-id` pair is written 4 times in `actionsHtml` / `actionFormHtml`. Acceptable, a helper would help.

4. Behaviour risk (low).
   - The tab button now has `data-section-id`, the same attribute the article uses. Code at lines 1926, 2302, 2401 does `document.querySelector('[data-section-id="..."]')`. It returns the article first (document order), so nothing breaks today, but it is a trap. Use a distinct name such as `data-tab-section-id`.
   - `submitActionForm(..., this.dataset.actionId || null)`: empty string maps to null. Fine.

5. Test file `tests/ui/test_0051_section_tab_titles_and_ids.py`.
   - `TAB_BUTTONS = "#columns button[onclick*='selectSectionTab']"` depends on the handler name in inline text, the thing this task removes. Select by `[data-tab-id]`.
   - Literals inside test bodies: `"text=pane-..."`, `"[data-toc-id]"`, `"border-indigo-600"`, `INJECTED_ELEMENTS`. Move to named constants like the others.
   - No test touches the other converted handlers (comment form, action buttons, history, tag editor, drag). The task claims they are fixed. Add a hostile-section-id test that opens the tag editor and submits a comment, or reduce the claim.

6. Docs.
   - The ADR bullet says target and action ids are "never interpolated". Finding 1 contradicts it until fixed.
   - `agents/ui-inventory.md` covers only the tab bar. Acceptable.
