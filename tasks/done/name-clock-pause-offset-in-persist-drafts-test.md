---
ui_principle: Test quality
adr: []
findings: []
severity: low
---

# Name the clock pause offset in the persist-drafts test

## Problem
`tests/ui/test_0017_persist_drafts.py` sets `CLOCK_PAUSE_MS = CLOCK_START_MS + 1000`. The literal `1000` is unnamed, and it is not clear that it must stay below the save debounce. Found in the code review of `harden-persist-drafts-test-timing`.

## Acceptance criteria
- [ ] The offset is a named constant (for example `CLOCK_PAUSE_OFFSET_MS`) and `CLOCK_PAUSE_MS` is built from it.
- [ ] The name or the test shows that the pause must stay below the debounce.
- [ ] Optional: `tests/ui/test_0052_sensitive_mode_memory_only.py` stops using `SAVE_WAIT_MS` sleeps (use a bounded wait on the stored state instead).

## Test plan
- Run `tests/ui/test_0017_persist_drafts.py`: 16 passed. No behaviour change.

## Implementation
- `tests/ui/test_0017_persist_drafts.py`: `CLOCK_PAUSE_OFFSET_BELOW_DEBOUNCE_MS = storage.DRAFTS.save_debounce_ms // 2` (150 ms; the old literal was 1000, above the 300 ms debounce). `CLOCK_PAUSE_MS` is built from it. The name states the constraint.
- `tests/ui/test_0052_sensitive_mode_memory_only.py`: new helper `wait_for_draft_save_window`. With sensitive mode off it waits (bounded by `WAIT_MS`) until the drafts key exists in localStorage, instead of a fixed sleep. With sensitive mode on nothing is ever stored, so a `SAVE_WAIT_MS` sleep stays there as the only way to prove a negative.
- Tests: test_0017 16 passed x5; test_0052 11 passed x5 (run one at a time). Backend suite: 361 passed.
- Open question: the old 1000 ms offset was above the debounce, so "below the debounce" changes the value; tests pass either way.
- Limitation: the sensitive-mode-on sleeps remain (negative assertion).

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (test-only). No review report files exist for this task in its worktree.
Honest notes: the pause is not load-bearing; the in-flight test does not fail without it. Follow-up `tighten-in-flight-test-pause-and-assert-offset-below-debounce`.
