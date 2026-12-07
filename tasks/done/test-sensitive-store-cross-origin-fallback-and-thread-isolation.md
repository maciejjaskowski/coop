---
ui_principle: No lost content
adr: [adr/0052-persist-drafts-in-local-storage.md]
findings: []
severity: low
priority: P2
---

# Test the sensitive store cross-origin fallback and thread isolation

## Problem
No test covers the fallback when `window.parent` is cross-origin or missing (the doc keeps its own `Map`), and no test checks that a draft of thread A is absent in thread B.

## Evidence
Reviews of task keep-drafts-across-thread-switch-in-sensitive-mode (see `tasks/done/keep-drafts-across-thread-switch-in-sensitive-mode/reviews/`).

## Acceptance criteria
- [ ] A UI test opens the doc alone (no parent) and checks that Draft and Outbox still work with the doc's own `Map`.
- [ ] A UI test checks that a draft typed in thread A is absent in thread B and still there after switching back.

## Test plan
- UI tests in `tests/ui/test_0052_sensitive_mode_thread_switch.py`.

## Notes
- Non-blocking follow-up from the batch 21 merge reviews.

## Implementation
- Added two UI tests to `tests/ui/test_0052_sensitive_mode_thread_switch.py`: a draft of thread A is empty in thread B and back after switching back; a doc opened alone (no parent) keeps its Draft and Outbox entry in its own `memoryStore` Map and writes nothing to `localStorage`.
- `two_docs` now seeds both docs with the section title "Alpha" so both threads share a section id (otherwise isolation could not be told from a key collision).
- Tests: the file passes (6 passed) via `scripts/ui_review_env.sh run`. Mutation checks on a `git archive` copy, each twice: `parentMemoryStore() || new Map()` to `|| null` fails the alone test; Draft key without the doc slug fails the isolation test (the mutant survived before the shared section title).
- Open question: the cross-origin parent branch (try/catch in `parentMemoryStore`) is not driven by a real cross-origin frame; the "no parent" case covers the fallback only through `window.parent === window`.
- Limit: the alone test reads the page-global `memoryStore` through `page.evaluate`.

## Review
- Round 1: feature APPROVED; UI APPROVED; code CHANGES REQUESTED.
- Rework (commit "task: sensitive-store-and-test-naming rework round 1") fixed the code findings; code round 2 APPROVED.
- Outcome: merged into upgrade. Follow-up filed: tasks/todo/cover-cross-origin-parent-memory-store-branch-with-a-real-cross-origin-frame.md (P3). Reports: tasks/done/sensitive-store-and-test-naming/reviews/.
