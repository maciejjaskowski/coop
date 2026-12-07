# Code review 2: stop-agent-from-the-thread (commit b22aeee), per agents/REVIEW_CODE.md

Verdict: APPROVED

Round 1 findings:
1. Stale v38 comment: FIXED (amended with the v101 pointer).
2. Unrelated `max-[768px]` change on collapse/expand/hide-outdated: FIXED, reverted to `max-md`. The remaining `max-[768px]` uses are only the new listener line and stop button (intended, 768 px and below).
3. Magic constants: touch size now uses `--touch-target-compact` (defined at line 825); glyph is a named constant `STOP_LISTENER_GLYPH`; the unneeded `listeners.stop_glyph` key is removed everywhere (no references left, ui-inventory updated).
4. i18n silent text: FIXED. `listeners.silent` and `listeners.silent_for` in en and pl, with `{minutes}`; used by `silentText`.
5. XSS: unchanged and safe (textContent, dataset); hostile-id test passes.
6. Tests: new tests for focus after poll, focus after join, failed clear, stable height. Names are behaviour-based; file name matches ADR 0011/0056.
7. Docs: ui-inventory section 18 matches the code (catalog keys). coop-api.md and architecture.md need no further change.

## Findings
1. (Nit) `updateListenerItem`: `item.querySelector(".doc-listener") || item.firstElementChild` is a fallback needed only on first build (the mark has no class yet); build the mark with class `doc-listener` in `buildListenerItem` and drop the fallback.
2. (Nit) The `catch (err)` binding is unused; use `catch {`.
3. (Nit) `POLL_WAIT_MS = 6000` in the focus test hard-codes about 2x the poll interval; derive it from the page POLL_MS if exposed.
