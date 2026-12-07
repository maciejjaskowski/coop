# Code review 1 - put-listener-stop-control-in-sticky-thread-bar (commit 6b74e0b)

Verdict: APPROVED

## Checked against agents/REVIEW_CODE.md
- Comments: only the template history block (v110 entry) was added. No code comments in JS or tests. The one-line module docstring in the new test is a nit (see 2).
- Magic constants: JS uses named `THREAD_BAR_STOP_GLYPH` and the CSS variables `--touch-target-compact` and `--touch-target-phone`; no raw 44 px/56 px in the template. Test constants are named (`TOUCH_MIN_TARGET_PX`, `THREAD_BAR_MAX_HEIGHT_PX`, `SLOW_CLEAR_MS`, `FOCUS_RING_COLOR`, ...).
- Docs: `agents/ui-inventory.md` updated in both the thread bar and Listeners sections. CONTEXT.md and architecture.md need no change. coop-api.md unaffected (no API change).
- i18n: literal `t("listeners.stop_all", ...)` key present in en and pl catalogs (plus reused `listeners.stop`).
- Test file name `test_0011_0056_stop_listener_in_sticky_thread_bar.py` carries ADR numbers.
- XSS: label via `setAttribute`/`title`, count via `textContent`; agent_id never goes through innerHTML.
- Tests and gates: see feature review (all passed; 4 mutants caught twice each).

## Findings
1. (low) `stopAllListeners` re-reads global `lastListeners` after the awaits to choose the focus target; correct, but relies on `stopListener` mutating the global. Fine for now.
2. (low) The test module docstring is a comment-like line; other ADR tests may do the same, so not blocking.
3. (low) `button.title` and `aria-label` are set to the same string every render; harmless.
