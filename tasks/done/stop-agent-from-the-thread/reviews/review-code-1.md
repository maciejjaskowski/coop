# Code review 1: stop-agent-from-the-thread (commit 93f45f7), per agents/REVIEW_CODE.md

Verdict: CHANGES REQUESTED

## Findings
1. Stale history comment in `_template/doc.html` (about lines 411-416, version history of v38): still says "design final: no clear affordance here ... this file never calls" POST /api/listeners/clear. It is now false. History blocks are allowed, but add a pointer ("superseded by v101") or amend the text so the file does not contradict itself.
2. Unrelated change: `#collapse-all`, `#expand-all`, `#hide-outdated` classes changed from `max-md:` to `max-[768px]:` in the same commit. It moves the touch-target breakpoint from 767 px to 768 px for those buttons. Not in the task, not in the v101 history text, no test. Revert it, or move it to its own task and state it in v101.
3. No code comments added in JS/Python (comments only in the history block). OK.
4. Magic constants: `STOP_LISTENER_CLASS` is a named constant. Test constants are named (WAIT_MS, TOUCH_MIN_TARGET_PX, ...). The 768 px breakpoint and 44 px come from the existing `--touch-target-phone` token and Tailwind variants; the same literal already appears elsewhere. `min-h-6 min-w-6` is the 24 px compact size: use `--touch-target-compact`, which already exists (`:root`, line 822). Minor.
5. XSS: agent id set via `textContent`, `dataset.agent`, and aria-label via `setAttribute`; the hostile-id test passes. OK.
6. i18n: `listeners.none`, `listeners.stop`, `listeners.stop_glyph` present in en and pl (parity OK). `listeners.stop_glyph` is a key for a glyph identical in both languages; acceptable but needless. Placeholder `{agent}` is used in both.
7. Docs: `agents/ui-inventory.md` section 18 updated (OK). Section 1.6 (home x) not touched, fine. `agents/coop-api.md` updated, but its sentence "No endpoint exists to clear a listener yourself; only a human does that" stays true; the added text is a long line (wrap at the file's width). `CONTEXT.md` Listener entry says "clear-only by the browser/owner" and needs no change; consider naming the thread-page control. `agents/architecture.md` has no implementation flags affected; no change needed. Template history block updated and version bumped to 101 (OK).
8. Tests: file name `test_0011_0056_...` matches ADRs 0011 and 0056 (OK). Tests are named for behaviour. Gap: no test that focus survives a poll (see feature review finding 1), and no test for a failed clear call. test_0049 edit is a justified assertion update (see feature review 5). One test is weak: `test_page_with_no_listener_says_no_agent_watches` has no assert beyond the wait (acceptable, wait is the assertion).
9. Code quality: `lastListeners` module state plus `stoppingAgents` set is simple; `stopListener` drops errors (see feature review 2). `renderListeners` rebuilds DOM on every poll (see feature review 1).
10. Task file and screenshots included; todo file removed (OK).
