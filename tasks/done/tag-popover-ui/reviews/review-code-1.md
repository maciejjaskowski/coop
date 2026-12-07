# Code review, round 1: tag-popover-ui

Verdict: CHANGES REQUESTED (finding 1 only; the rest are nits)

1. [medium] `_template/doc.html` `noteEditSectionHtml()`: unrelated `md:shrink-0` added on the note edit Save/Cancel div; the tag editor inner Save/Cancel div (same markup) was the likely target. Revert/relocate.
2. [ok] No code comments in new JS or tests (template history block is the allowed exception).
3. [low] Magic constants: JS uses `TAG_POPOVER_GAP_PX` (4) and `TAG_POPOVER_VIEWPORT_MARGIN_PX` (8), named, at file top. Their values duplicate Tailwind classes (`left-2` = 8 px, `w-96` = 384) and the tests repeat them as test constants. Acceptable: no config.yaml route exists for client layout constants. Nit.
4. [low] Naming: `tagEditorToggle(editor)` returns a button; `tagEditorToggleButton` is clearer. Nit.
5. [low] `positionTagEditor` sets both CSS variables at every breakpoint though each is used at one only. Harmless.
6. [low] No null guard in `positionTagEditor` for a missing toggle button.
7. [ok] Test file names carry 0051; test function names follow the existing sentence style (as in `test_0051_tag_editor_dismiss.py`). No new `t()` keys; existing keys literal.
8. [ok] XSS: `escapeHtml` on the attribute, `CSS.escape` in the selector.
9. [ok] `agents/ui-inventory.md` in sync with v118-v120. coop-api.md and architecture.md flags: no API or flag change.
10. [ok] Template history entries v118-v120 present (numbers renumbered at merge).
11. Test runs and mutants: see review-feature-1.md (all pass; all 3 mutants killed).
