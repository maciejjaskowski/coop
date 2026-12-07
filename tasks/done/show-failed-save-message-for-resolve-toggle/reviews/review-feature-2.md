# Feature review, round 2: show-failed-save-message-for-resolve-toggle

Rework commit 06b705d (prev ef8a92b).

## Round 1 blocker
Fixed. Probe: 12 sections, failing PUT (500), Resolve on section 10 (index 9), viewport height 800.
| Width | Toast top / bottom (px) | In viewport |
|---|---|---|
| 375 | 726 / 784 | yes |
| 768 | 746 / 784 | yes |
| 1440 | 746 / 784 | yes |
Screenshots: `screenshots/review-failed-toast-{375,768,1440}-2.png`. Button reverts to "Resolve"; message names the section ("Section 9 was not saved. The section is as before."); the toast does not overlap the clicked Resolve button; focus stays on the Resolve button.

## Other checks
- Clearing: the next click clears the message (a successful retry leaves textContent "" and the box hidden by `empty:hidden`).
- Poll re-render: new test passes (message survives).
- Round 1 minor items: focus test added; poll test added; limitation "second failure replaces first" unchanged and accepted.
- UI file: 20 passed (first run, incl. all new tests). Round 1 notes ask for no change of backend; no backend file touched.

## Mutation check (git archive copy)
1. Removed the `setResolveSaveError(resolveSaveFailedMessage(sectionId))` line: 8 failed (status, escape, 3x viewport, no-move, focus, poll), 12 passed.
2. Removed `fixed ... pointer-events-none` classes (toast non-fixed again): 4 failed (3x below-fold viewport, no-move), 16 passed.
The new tests do detect both regressions.

Verdict: APPROVED
