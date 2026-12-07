# Code review round 3: sensitive-mode-keeps-drafts-in-memory (commit 83d63df)

Verdict: APPROVED

Runs: backend `.venv/bin/python -m pytest -q -p no:tach` = 306 passed, 1 skipped. New UI file alone = 11 passed.

## Round 2 blocking items
1. Stale helper names in agents/ui-inventory.md: fixed. It now names readContentJson/writeContentJson (memoryStore, Drafts and Outbox only) and readStoredJson/writeStoredJson (plain localStorage, preferences). No other agents/*.md mentions these helpers.
2. New texts documented: fixed. ui-inventory.md describes #sensitive-note and its text, the badge tooltip (SENSITIVE_BADGE_HINT), and both banner notes (UNSENT_NOTE_MEMORY_ONLY / UNSENT_NOTE_SAVED).

## New code
- #sensitive-note element sits next to #sensitive-badge in the title row, hidden by default, filled and shown only when SENSITIVE_MODE is on. SENSITIVE_NOTE sits with the other notes beside SENSITIVE_MODE; no code comments; no inline string.
- v61 changelog line mentions #sensitive-note and matches the code.
- Tests (11): new mode on/off visible-note test at 375 px (includes Send button inside viewport) and badge-without-hint test when mode is off close the round 2 gap. Both monkeypatch SENSITIVE, so it is restored.

## Non-blocking
- Test constants NOTE_TEXT, BADGE_HINT_PART, MARKER etc. are duplicated literals of template strings; acceptable for UI text assertions.
- Selector/timing constants are still copied across test files (carried over from rounds 1 and 2); WAIT_MS = 15000 still a bare number.
