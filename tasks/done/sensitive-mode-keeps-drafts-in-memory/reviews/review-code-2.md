# Code review round 2: sensitive-mode-keeps-drafts-in-memory (rework commit b2d7f58)

Verdict: CHANGES REQUESTED

Runs: backend `.venv/bin/python -m pytest -q -p no:tach` = 306 passed, 1 skipped. New UI file alone = 8 passed.

## Round 1 items
- Default-mode test sets SENSITIVE explicitly (monkeypatch True, test renamed): done.
- SEND_BUTTON removed from the new file: done.
- Duplicated selectors (COMMENT_BOX, VISIBLE_COMMENT_BOX, FAILED, SAVE_WAIT_MS) still copied across test files; this round adds more constants (AUTO_OPEN, MARKER, FOLD_TOGGLE, BANNER, BADGE). Non-blocking, as in round 1.

## Blocking
1. Docs out of sync. agents/ui-inventory.md (Draft bullet, added in round 1) still says `readStoredJson()` and `writeStoredJson()` use `memoryStore`. After the rework those two functions use only `localStorage`; `readContentJson()` and `writeContentJson()` use `memoryStore`. Fix the names. ui-inventory.md was not touched in this commit.
2. ui-inventory.md does not describe the two new user-visible texts: the failed-send banner note (memory-only vs saved in this browser) and the Sensitive badge tooltip. Add them to the banner and badge entries (the grep found no "saved in this browser" or "sensitive-badge" mention there).

## Checked, fine
- Naming: readContentJson/writeContentJson delegate to readStoredJson/writeStoredJson when the mode is off, so no duplicated localStorage code. Preferences (change-viewed, auto-open, reply-fold) keep using the Stored pair and stay in localStorage; the v61 changelog says this and matches the code.
- Constants UNSENT_NOTE_SAVED, UNSENT_NOTE_MEMORY_ONLY, SENSITIVE_BADGE_HINT are declared next to SENSITIVE_MODE, used once each, no code comments. No magic strings left in updateOfflineBanner.
- New follow-up task keep-drafts-across-thread-switch-in-sensitive-mode.md: front matter (ui_principle, adr [0052], findings [], severity) parses and matches sibling task files; added to prioritized.csv.
- New tests: three added (preferences stay in localStorage, banner text parametrized on/off, badge hint). They monkeypatch SENSITIVE explicitly and restore it.

## Non-blocking
- WAIT_MS = 15000 is a bare number in the test; derive it from a named timeout or a shared constant.
- The preferences test is long (two reloads, mixed assertions); consider splitting into auto-open/fold and change-marker tests.
- readContentJson parses memory data without try/catch, unlike readStoredJson; harmless because only this code writes it.
- Badge hint is tested only for the mode-on case; add the mode-off case (title absent).
