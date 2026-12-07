# Code review 4: sensitive-mode-keeps-drafts-in-memory (HEAD 83c540c)

Verdict: APPROVED

## Rework 3 (83d63df..83c540c)
- `#sensitive-note` is an inline `<span>` in the title row; text set from `SENSITIVE_NOTE`, tooltip from `SENSITIVE_BADGE_HINT` (same constant as the badge, no duplicated string).
- No comments in the new code; no new magic constants (message strings are named constants; no tunable values added).
- 0052 tests still pin intent: mode on/off, 375 px visibility and Send button inside viewport, text equality with NOTE_TEXT, badge hint, memory-only, purge, preferences.

## Merge
- `git diff upgrade HEAD -- _template/doc.html`: every hunk belongs to sensitive mode (v62 header, changelog, `#sensitive-note` span, constants, `memoryStore`, `purgeStoredPersistence`, `readContentJson`/`writeContentJson`, `persistOutbox`/`storedDrafts`/`writeDraft`/`restoreOutbox` switch, banner note). Nothing from `upgrade` lost or duplicated. Header is v62; changelog has v61 (escape) and v62 (sensitive mode).
- `tasks/prioritized.csv`: no duplicate rows; only change vs upgrade is removal of this task and addition of the two follow-ups; no row for a task already in tasks/done.
- tasks/done: task file + dir with 8 reviews, screenshots. todo file removed. Follow-ups `keep-drafts-across-thread-switch-in-sensitive-mode` and `show-sensitive-note-in-sticky-thread-bar` have valid front matter and are listed in the csv.

## Tests
- Backend: 308 passed, 1 skipped (includes test_template_version_tagging).
- UI test_sticky_thread_header_and_toc_scroll_spy: 42 passed.
- UI test_0052_sensitive_mode_memory_only: 11 passed (no CDN flake).

## Minor (not blocking)
- `agents/ui-inventory.md` says "template v61: readContentJson()..." but the change is in v62. Fix the number when next touching the file.
