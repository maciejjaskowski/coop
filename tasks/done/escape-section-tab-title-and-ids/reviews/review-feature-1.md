# Feature review, round 1: escape-section-tab-title-and-ids

Commit d2f7286, template v61. Verdict: **CHANGES REQUESTED**

## Checks run
- New UI file alone: 4 passed.
- Backend `.venv/bin/python -m pytest -q -p no:tach`: 299 passed, 1 skipped.
- Implementer reports 3 of 4 UI tests fail on the old doc.html (the normal-titles test passes). I did not repeat this. The tests are sound in design: hostile titles, tab ids and a section id, with window flags and an injected-element count.
- Code inspection: tab buttons (line 2129) use `escapeHtml(t.title)` and `this.dataset` values. The converted handlers use escaped `data-*` attributes and `this.dataset`: comment submit, action buttons, action form submit and cancel, history compare, change marker and close, tag editor, awaiting-input clear, toc link, section drag handles. The patterns look behaviour-preserving. Tab switching, the normal-titles test and the toc click are covered by the tests. Comment submit, action buttons, history compare, drag and tag editor have no new test. They rely on the existing suites, which pass in the backend run only. I did not run the whole UI suite.

## Findings (blocking)
Target ids are section ids or tab ids. The criterion says section and tab ids must never end up in an inline `onclick` string. These sites still break it, or are unescaped attributes:

1. `_template/doc.html:1136`: `oninput="updateActionPreview('${targetId}')"` in `actionFormHtml`. This is an inline handler string with a raw target id. It runs on every keystroke in the action form.
2. `_template/doc.html:1640`: `onchange="toggleHistoryPick('${target.id}', ${v.index})"`. This is the history checkbox. Raw target id in an inline handler.
3. `_template/doc.html:991`: `data-compose-for="${target.id}"` is unescaped in a double-quoted attribute. A section id with `"` breaks out and injects attributes or elements.
4. `_template/doc.html:1126` and `1135`: `previewId = "action-preview-" + targetId` is used as `id="${previewId}"` with no `escapeHtml`. Same attribute breakout.

The hostile-section-id test only clicks a tab and the toc link. It never opens the action form, the history panel or the comment form, so it does not detect the four sites above. Finding 3 is a plain unescaped attribute that renders with every comment form. I read it statically and did not run it. The author should confirm why the hostile-section-id test does not catch it.

## Judgement on server-generated ids
Entry, note, task and pending-comment ids in `onclick` (lines 875, 876, 1299, 1302, 1303, 1315, 3454, 3457 `data-task-id="${t.id}"`): acceptable for this task. The criteria name section and tab ids only. The author lists these as a known limitation. Required: add a follow-up task (all inline ids in `onclick`, with one delegated handler) and write it in the ADR 0051 "still open" list. Check that the ADR has this entry; the implementer said the note on section tab titles was removed.

## Requested changes
- Fix findings 1 to 4: use `data-*` with `escapeHtml` and `this.dataset`, or escape the attribute. Escape `previewId` in the id attribute (and in the `getElementById` lookup in `updateActionPreview`, which uses the raw id; keep it working).
- Extend the hostile-section-id test: open the action form ("+ new action"), type into it, open the history panel and toggle a pick, and assert no flag is set and no injected element appears. Show that it fails without the fix.
- Create the follow-up task for server-generated ids and list it in ADR 0051.
