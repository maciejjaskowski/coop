---
ui_principle: Consistency
adr: [adr/0052-persist-drafts-in-local-storage.md]
findings: []
severity: low
priority: P2
---

# Tidy the sensitive store helpers

## Problem
Small code and doc issues in the sensitive store change: the name `sensitiveMemoryStore` is written in both `index.html` and `_template/doc.html` (no single source); `parentMemoryStore()` checks `.get` but must also check `.set`; `open_split_pane` in the test has an unused `second_slug` parameter; the test uses a `+200 ms` literal; the ui-inventory bullet about the Draft is very long and should be split.

## Evidence
Reviews of task keep-drafts-across-thread-switch-in-sensitive-mode (see `tasks/done/keep-drafts-across-thread-switch-in-sensitive-mode/reviews/`).

## Acceptance criteria
- [ ] One named constant or documented contract for the store name in both files.
- [ ] `parentMemoryStore()` also checks that `.set` is a function.
- [ ] The unused `second_slug` parameter is removed; the 200 ms wait is a named constant.
- [ ] The long ui-inventory bullet is split into shorter bullets.
- [ ] The template version and the changelog are bumped (the template changes).

## Test plan
- Existing tests in `tests/ui/test_0052_sensitive_mode_thread_switch.py` stay green.

## Notes
- Non-blocking follow-up from the batch 21 merge reviews.

## Implementation
- The store name `SENSITIVE_MEMORY_STORE_NAME` now lives only in the new shared script `_template/sensitive-memory-store-name.js`, loaded by `index.html` and `_template/doc.html` through `loadSharedScripts`. Both inline definitions are gone.
- `parentMemoryStore()` accepts the parent store only when `get` and `set` are functions.
- Test file: `open_split_pane` lost its unused `second_slug` parameter; the 200 ms wait is `DEBOUNCE_MARGIN_MS` (inside `DRAFT_SAVED_WAIT_MS`).
- `agents/ui-inventory.md`: the long Draft bullet is split into sub-bullets (sensitive mode, shared store, notes, failed-send banner, mode off, restore).
- Template version 117 to 118 with a history entry. Script-order lists in `tests/test_replace_document_write_in_page_script_loading.py` and `tests/ui/test_replace_document_write_in_page_script_loading.py` now include the new script.
- New UI test `test_parent_store_without_a_set_function_is_ignored_and_the_outbox_still_works`. Mutation check (removing the `set` check) fails it twice on a `git archive` copy.
- Tests: backend `-p no:tach --ignore=tests/ui` 629 passed; `tach check`; UI files (one at a time): thread_switch 7 passed, sensitive_mode_memory_only 11 passed, show_error_when_a_shared_script_fails_to_load 36 passed, replace_document_write_in_page_script_loading 4 passed.
- Open question: the store name is a new shared file (one more request per page); the alternative was a server-side placeholder.
- Limit: `scripts` and `scripts/bridges` suites were not run for this task (no change there).

## Review
- Round 1: feature APPROVED; UI APPROVED; code CHANGES REQUESTED.
- Rework (commit "task: sensitive-store-and-test-naming rework round 1") fixed the code findings; code round 2 APPROVED.
- Outcome: merged into upgrade. Template v129 (shared sensitive-memory-store-name.js). Reports: tasks/done/sensitive-store-and-test-naming/reviews/.
