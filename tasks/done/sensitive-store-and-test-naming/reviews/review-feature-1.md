# Feature review 1 - batch sensitive-store-and-test-naming

Verdict: APPROVED

Checks: backend `-p no:tach --ignore=tests/ui` 652 passed; `tach check` ok. UI (one file at a time, `scripts/ui_review_env.sh run`): thread_switch 7, sticky note 21, persist_drafts 16, dynamic_strings 29, search_box_placeholder_fit 6 (+4 skipped), replace_document_write 4: all pass.
Mutants on a `git archive` copy (temp dir deleted), each twice:
- Draft key without doc slug: isolation test fails (killed).
- `parentMemoryStore() || new Map()` -> `|| null`: the alone test and the no-`set` test fail (killed).
- `.set` check dropped: the no-`set` test fails (killed).
- `// 2` -> `* 2` in `tests/draft_timing.py`: new fast test fails (killed).

Per task:
1. test-sensitive-store-cross-origin-fallback-and-thread-isolation: both ACs met. Isolation test is real (both docs share section id "Alpha"). The alone test covers the no-parent fallback only; real cross-origin parent is not driven (admitted, non-blocking; the try/catch is uncovered).
2. tidy-sensitive-store-helpers: all ACs met. One shared script, `.set` check, unused parameter gone, named wait, ui-inventory bullet split, version bumped. The extra page request is accepted (small static file).
3. name-test-constants-in-sticky-note-and-search-tests: met. Wait is now a condition wait; `LONG_TITLE` factor named; new long purpose/title test with a visibility guard against vacuity.
4. rename-tmarkup-helper: met in code, docs, tests. See code finding 1 for one leftover.
5. name-the-debounce-margin: met. Surviving mutant is a pure rename (judged acceptable). The missing one-line comment is correct: dev-practices forbids comments.
6. move-pure-constant-offset-test-out-of-ui-module: met. Fast test, 0.02 s, kills `* 2`.

Findings (non-blocking):
1. Cross-origin parent branch of `parentMemoryStore()` remains unverified by a real cross-origin frame (follow-up task optional).
2. Task 5 and the search-test rename have no behavioural mutant; accepted.
