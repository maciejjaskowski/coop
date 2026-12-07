# Feature review, round 2: sensitive-mode-keeps-drafts-in-memory

Reviewed commit b2d7f58 (rework 1). Note: the branch HEAD moved to 83d63df (rework 2) while I reviewed. Live checks and the new UI file were run on a `git archive` copy of b2d7f58 in a temp dir; the other UI files and backend ran on the worktree (HEAD at that time, rework 2 touches only doc.html (7 lines), ui-inventory.md and the new test file). Verdict: **APPROVED**

## Round 1 finding 1 (preferences regression): fixed
- `readStoredJson`/`writeStoredJson` are plain `localStorage` again (doc.html ~3885-3900).
- Only `readContentJson`/`writeContentJson` use `memoryStore` when `SENSITIVE_MODE` is on; their only callers are the Outbox save/restore and Drafts save/restore (lines 3924-4073). Change-viewed, auto-open and reply-fold still use `readStoredJson`/`writeStoredJson`.
- No order dependence: the change-viewed load at line ~1700 now touches only `localStorage`, no TDZ on `SENSITIVE_MODE` or `memoryStore`. `readContentJson` is first used after both are defined.

## Live check (Chrome, hubs 8263 default and 8264 `INTERACTIVE_DOCS_SENSITIVE=0`, stopped by PID, both ports closed after)
- 8263 (mode on): localStorage keys = auto-open, change-viewed, collapse, reply-fold. No Draft or Outbox key, no secret text. After reload: auto-open still checked, folded reply still hidden, change-viewed key present, Draft empty, 0 failed bubbles, no page errors.
- 8264 (mode off): same four keys plus `interactive-docs-draft` and `interactive-docs-outbox` with the secret text. After reload: Draft restored, 1 failed bubble, preferences kept.
- Failed-send banner, mode on: "...kept only in this tab and not saved. It is lost if you reload or close this page. Use copy text to keep it. Retrying automatically." Mode off: "...saved in this browser, retrying automatically." Correct per mode.
- Badge: mode on, visible, title "Sensitive mode: text you type and messages that are not sent yet are kept in memory only. They are not saved, and they are lost if you reload, close the tab or switch to another thread." Mode off: hidden, no title.

## Follow-up task
`tasks/todo/keep-drafts-across-thread-switch-in-sensitive-mode.md` exists and `tasks/prioritized.csv` has the row.

## Tests
- New UI file at b2d7f58: 8 passed. Worktree HEAD (83d63df) copy: 8 passed in my earlier run; the file now has 11 collected cases.
- test_0017_persist_drafts 15 passed, test_0017_offline_outbox 2 passed, test_sticky_thread_header_and_toc_scroll_spy 42 passed (each run alone). Backend: 306 passed, 1 skipped.

## Is the "fails before the fix" proof adequate?
Yes. I copied the tree to a temp dir (worktree untouched), put 95e3a6c's `doc.html` in it, and ran the new UI file: 4 failed, 7 passed. Failures: the preferences test (`test_mode_on_keeps_preferences_in_local_storage_while_content_stays_in_memory`), the mode-on banner case, the badge hint test and the 375 note test. So the preferences test does catch the round 1 regression. The same tests pass on b2d7f58. The test also covers the content half (Draft not restored, so memory-only still holds).

## Findings
None blocking. Carry-over from round 1, optional: the other-docs purge scope (finding 2) stays as accepted in the ADR; the one-off persist_drafts flake did not recur (3 clean runs).
