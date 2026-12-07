---
ui_principle: none
adr: []
findings: []
severity: low
priority: P2
---

# Name the constants in the sticky note and search box tests

## Problem
The tests use unnamed values: `page.wait_for_timeout(100)` in `open_long_thread` of `tests/ui/test_0052_sensitive_note_in_thread_bar.py`, and `LONG_TITLE` with a bare `* 3` in `tests/ui/test_0054_search_box_placeholder_fit.py`. The sticky note tests also have no case with a long purpose line or a long title.

## Evidence
Code review 1 of show-sensitive-note-in-sticky-thread-bar and of shorten-search-box-placeholder-at-xl-with-long-title (`tasks/done/<task>/reviews/review-code-1.md`).

## Acceptance criteria
- [ ] The wait is a named constant, or a wait on a condition.
- [ ] The factor of `LONG_TITLE` has a name.
- [ ] A sticky note test covers a long purpose line and a long title.

## Test plan
- The two test files pass when run alone, 5 times in a row.

## Notes
- Non-blocking follow-up from the batch 19 reviews.

## Implementation
- `tests/ui/test_0052_sensitive_note_in_thread_bar.py`: `wait_for_timeout(100)` replaced by waiting for the condition `SCROLLED_TO_END_JS`; new parametrized test `test_note_stays_inside_the_thread_bar_with_a_long_purpose_line_or_title` (long purpose line and long title, widths 1440/1280/768/375) with named constants `LONG_SENTENCE`, `LONG_SENTENCE_REPEAT_COUNT`, `LONG_TEXT`, `NOTE_WITH_LONG_PURPOSE`. The test also asserts the purpose line is visible, so a hidden purpose (the pinned-note preview hides a one-line note) cannot make the test vacuous.
- `tests/ui/seeding.py`: `seed_doc` takes an optional `shared_note`.
- `tests/ui/test_0054_search_box_placeholder_fit.py`: `LONG_TITLE` built from `LONG_TITLE_SENTENCE * LONG_TITLE_REPEAT_COUNT`.
- Tests: both files pass 5 times in a row, run alone (21 passed and 5 passed, 4 skipped each time). Mutation checks on a `git archive` copy, each twice: purpose `truncate` removed fails the 4 long-purpose cases. Title wrapping mutant (removing `whitespace-nowrap` and `truncate` of the title) fails all tests of the file, including the long-title cases.
- Open question: no single-class mutant isolates the long-title case; it guards title wrapping only together with the other cases.
- Limit: the search test change is a pure rename of a literal, so no mutation applies.

## Review
- Round 1: feature APPROVED; UI APPROVED; code CHANGES REQUESTED.
- Rework (commit "task: sensitive-store-and-test-naming rework round 1") fixed the code findings; code round 2 APPROVED.
- Outcome: merged into upgrade.  Reports: tasks/done/sensitive-store-and-test-naming/reviews/.
