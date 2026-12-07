# Feature review 2: investigate-covered-controls-in-tab-walk (rework 1a30a0d)

Finding 1 (identical screenshots): fixed. `before-shift-tab-375.png` (md5 13275b76...) and `after-shift-tab-375.png` (md5 a9dc777a...) differ. Same fixture (Tab Walk Check, Notes, Pricing). Before: the shared-note header row, `Edit` and `Seen by Claude` are hidden behind the bars. After: `Edit` is visible and focused below the bars. No old PNGs remain (only these 2 files; tree search found no others).
Finding 2 (different fixture): fixed, same fixture in both.
Finding 3 (Tab cases weak): fixed in the task note. It now says the 3 Shift+Tab cases fail without the rule and the Tab cases pass.

Evidence:
- Mutation on a git-archive copy, rule removed from `_template/doc.html`: run 1: 4 failed (3 Shift+Tab, plus 1280-Tab once), 2 passed. Re-run of the 1280 Tab case alone: passed. The Tab walk at 1280 is therefore at most flaky under mutation; note text ("Tab cases still pass") matches the stable result. Not blocking.
- Shipped test: 6 passed (61 s). Backend: 328 passed, 1 skipped.
- `_template/doc.html` untouched in the task: yes.

Verdict: APPROVED
