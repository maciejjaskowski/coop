# Code review 1 - ui-lang-and-popover-clamp

Verdict: CHANGES REQUESTED (nits only, no functional blocker)

1. tests/ui/test_0054_open_thread_follows_index_language.py: `FRAME_SWITCHER_ENGLISH_BUTTON` is unused; delete it.
2. Same file: `FRAME_SWITCHER_POLISH_BUTTON` and `POLISH_BUTTON` hold the same selector. Keep one name (it is used for both the index and the frame locator); the two names suggest a difference that does not exist.
3. Same file: `FRAME_TIMEOUT_MS` is also used for the notice wait; rename to a neutral name (for example `RENDER_TIMEOUT_MS`, as in the 0051 file). Minor.
4. Same file: the raw `"a" * 300`, "#new-doc-title" and `"window.__noReloadMarker"` literals are inline; acceptable in tests, optional to name.

Checked OK: no code comments (history only in the template header); template header v125 equals the highest history entry, v124 then v125 ascending; no new magic constants in the template (`STICKY_BAR_SELECTORS`, `TAG_POPOVER_GAP_PX` are named); no new t() keys; no new unescaped HTML (ADR 0051 unaffected); test file names carry ADR numbers (0054 i18n; 0051 file extended); agents/ui-inventory.md updated for both changes. Tests: backend 651 passed, `tach check` clean, both UI files pass.
Mutation check (copy in mktemp, deleted): listener, clamp and wrong-offset mutants each killed 2 of 2 runs.
