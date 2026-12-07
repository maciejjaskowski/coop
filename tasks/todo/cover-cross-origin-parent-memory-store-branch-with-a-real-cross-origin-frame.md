---
ui_principle: No lost content
adr: [adr/0052-persist-drafts-in-local-storage.md]
findings: []
severity: low
priority: P3
---

# Cover the cross-origin parent memory store branch with a real cross-origin frame

## Problem
The cross-origin try/catch branch of `parentMemoryStore()` is covered only by the no-parent fallback, not by a doc that runs in a frame with a real cross-origin parent.

## Evidence
- Code review 2 of sensitive-store-and-test-naming (non-blocking note).

## Acceptance criteria
- [ ] A test loads the doc in a real cross-origin frame and shows that `parentMemoryStore()` falls back to the doc's own `Map` without an error.
- [ ] The test fails when the try/catch is removed.

## Test plan
- Run the new test file alone; backend `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`.
