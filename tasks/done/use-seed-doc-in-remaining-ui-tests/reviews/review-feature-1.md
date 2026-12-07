# Feature review 1: use-seed-doc-in-remaining-ui-tests (commit 13599e8)

Verdict: APPROVED

UI review: N/A (tests only).

## Acceptance criteria
- Three files use `seed_doc` / `COMMENT_BOX` from `tests/ui/seeding.py`: met. No inline create-doc loops remain; no local `COMMENT_BOX` copy remains.
- `rg "Comment here" tests`: finds `seeding.py:5` and `test_0054_static_chrome_strings.py:45` (`ENGLISH_COMMENT_PLACEHOLDER = "Comment here…"`). The claimed deviation is true: it is expected catalog text, not a selector. Accepted.
- Repeated create-doc loops call one helper (`create_thread` -> `seed_doc`): met.
- Behaviour kept: same titles, bodies, notes. Comment-box height now uses `locator.first.evaluate` (waits for attach; same element and metric).

## Evidence
- Commit holds all claimed files (3 tests, todo->review task move). `git status` clean.
- Each file run once, alone, `-m ui`: auto-open 6 passed; tab-walk 6 passed; sticky-header 42 passed. No skips.
- Mutation (git archive copy): COMMENT_BOX broken -> auto-open errors, `test_comment_box_is_compact` fails. `seed_doc` section loop emptied -> sticky-header tests fail (purpose-line/first-real-section tests).

## Blocking
None.

## Non-blocking
1. `create_thread` order changed: note is now set after sections (was before). No test depends on the order; passes.
2. Emptying `seed_doc` sections does not fail the tab-walk or auto-open files (default sections still exist), so those two files are weakly sensitive to seeding. Pre-existing property.
3. `create_thread` collapses duplicate section titles through `dict`. No caller uses duplicates.
