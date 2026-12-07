---
ui_principle: Consistency
adr: []
findings: []
severity: low
priority: P2
---

# Name the inline 200 ms margin in the persist-drafts UI test

## Problem
`DEBOUNCE_ELAPSED_WAIT_MS = storage.DRAFTS.save_debounce_ms + 200` in `tests/ui/test_0017_persist_drafts.py` has an unnamed `200`. A reader cannot tell it is the margin past the debounce.

## Evidence
- Code review of tighten-in-flight-test-pause-and-assert-offset-below-debounce (non-blocking).

## Acceptance criteria
- [ ] The `200` is a named constant (for example `DEBOUNCE_MARGIN_MS`) with a one-line comment.
- [ ] `DEBOUNCE_ELAPSED_WAIT_MS` uses it. The module still passes.

## Test plan
- Run `tests/ui/test_0017_persist_drafts.py` through `scripts/ui_review_env.sh run`.

## Implementation
- `tests/ui/test_0017_persist_drafts.py`: the literal `200` is now `DEBOUNCE_MARGIN_MS`; `DEBOUNCE_ELAPSED_WAIT_MS = storage.DRAFTS.save_debounce_ms + DEBOUNCE_MARGIN_MS`.
- Tests: the file passes (17 passed) via `scripts/ui_review_env.sh run`.
- Open question: the task asks for a one-line comment on the constant. `agents/dev-practices.md` forbids code comments (a comment means a better name is needed), so the name `DEBOUNCE_MARGIN_MS` carries the meaning and no comment was added.
- Limit: a rename keeps behaviour; a mutant (`DEBOUNCE_MARGIN_MS = -200`) survives twice, because the wait runs while the page clock is paused and the margin has no effect on any assertion.

## Review
- Round 1: feature APPROVED; UI APPROVED; code CHANGES REQUESTED.
- Rework (commit "task: sensitive-store-and-test-naming rework round 1") fixed the code findings; code round 2 APPROVED.
- Outcome: merged into upgrade.  Reports: tasks/done/sensitive-store-and-test-naming/reviews/.
