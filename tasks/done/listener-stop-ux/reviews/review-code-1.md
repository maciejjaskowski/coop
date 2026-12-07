# Code review 1: listener-stop-ux (5 tasks)

Verdict: APPROVED (no blocking findings; low nits).

Checked against agents/REVIEW_CODE.md: no code comments added (history block in `_template/doc.html` excepted, entries v117-v119 present; renumbering at merge is the orchestrator's job); no new magic constants (`LISTENERS_OVERFLOW_TOLERANCE_PX`, test constants named); catalog keys literal in t() calls, `listeners.more_hint` and reused `listeners.stop_failed` in en and pl; XSS: new text set by `textContent` (hint) and `setResolveSaveError` (textContent), agent id never in innerHTML (ADR 0051 ok); test names carry `adr_0056`; file name matches 0011_0056; no coop-api.md or architecture.md change needed (no endpoint or flag change). Tests: backend 616, scripts 157, bridges 117, tach ok, UI file 34 passed; three mutations killed (see feature review).

## Findings (low)
1. Naming/coupling (task 1): stop failure reuses `setResolveSaveError` / `#resolve-save-error`. Works and is small, but the name now lies; the implementer flagged it. Suggest a follow-up rename to a generic name (e.g. `setStatusToast`) and, if CONTEXT.md gets a term, add it there. Not blocking.
2. Docs: `agents/ui-inventory.md` line ~982 lists the section 18 catalog keys but not `listeners.more_hint` (and `listeners.stop_all`, pre-existing). Line ~993 says "see the Resolve save error note" but no such note exists (only a mention near line 206); point at the real place or drop the reference.
3. Task 3 guard: see feature review finding 1 (memory deleted by any newer response; reordered older response can re-show the agent once).
4. Tests: new constants (`SAVE_ERROR`, `MORE_HINT`, `STATE_ROUTE`, `HAND_OVER_STOP` ...) are scattered mid-file, undoing the grouping that task 4 just did. `HeldStateResponse.wait_until_held` loops with no timeout (hangs the run if the poll never fires). `COMPACT_TOUCH_TARGET_PX = 24` duplicates the CSS `--touch-target-compact` value.
5. `updateListenersMoreHint` reads layout (scrollHeight) on every render; negligible at current sizes.
