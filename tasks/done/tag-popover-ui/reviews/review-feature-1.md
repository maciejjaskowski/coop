# Feature review, round 1: tag-popover-ui (v118-v120)

Verdict: CHANGES REQUESTED

Checked: acceptance text of the 4 tasks, `git diff upgrade...HEAD`, ui-inventory Tags section, ADR 0051 escaping.
Run: backend 634 passed; scripts 170 passed, 2 failed (known stale CSV); scripts/bridges 117 passed; `tach check` OK.
UI (one file at a time): phone_position 4, clear_of_neighbour 7, toggle_link 2, popover_fit 7: all pass.
Mutants in a minimal copy (each run twice, copy deleted): no positionTagEditor call -> 4 failed; previousElementSibling -> 1 failed; always-open-right -> 1 failed. All killed.

1. [medium] Stray template change. `noteEditSectionHtml()` (note edit form) got `md:shrink-0` on its Save/Cancel div. It is not in any task and not in the template history. It looks like a sed that matched the identical `<div class="flex gap-2">` line in the wrong place: the intended target is the tag editor Save/Cancel div, which still has no `shrink-0`, so the 384 px row can squeeze the buttons. Revert the note edit change; decide on the tag editor line.
2. [low, design] 384 px wide popover beside the button from 768 up: acceptable. Task 2 says "reposition it, or add spacing" and the ACs are met (no overlap at 768/1280/1440, click reaches the next +tag, bounding-box test). The width change is a consequence of the one-row layout needed to stay inside the ~58 px row gap. It is documented in ui-inventory and the template history. Not blocking.
3. [low] Phone popover is not clamped below the sticky thread bar (`--sticky-clearance`, 3.5 rem + gap). The "above" branch uses only the 8 px margin, so the popover can sit under the bar. Task 1 AC says "inside the viewport (8 px margins)", so the AC is met, and the implementer flagged it. Follow-up task, not blocking.
4. [low] Both sides without room: `positionTagEditor()` falls back to the left side with no check, so the popover can cover its own button (implementer flagged). Only on very narrow tablets with a mid-row button. Follow-up task, not blocking.
5. [low] `tagEditorToggle()` can return null (`positionTagEditor` would throw); `closeOpenTagEditors` guards it, `positionTagEditor` does not. Unlikely; nit.
6. [info] XSS (ADR 0051): `data-tag-editor-for` uses `escapeHtml(sectionId)` (attribute-safe, quotes escaped) and the selector uses `CSS.escape`, so a quote or bracket in a section id cannot break out. OK. Tests cover attribute equality only, not a hostile id; nit.
7. [info] Contrast hover/focus test takes ~100 s for one file; acceptable, note for the orchestrator.

Acceptance: task 1 met, task 2 met, task 3 met (attribute link, Escape focus, version+changelog), task 4 met (hover/focus 4.5:1; I did not re-run the implementer's hover mutation).
