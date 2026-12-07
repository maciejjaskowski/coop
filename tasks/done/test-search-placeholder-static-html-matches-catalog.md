---
ui_principle: No lost content
adr: []
findings: []
severity: low
priority: P2
---

# Test that the search box strings agree with the catalog

## Problem
No test pins the search box strings against the message catalog: the static HTML literals for placeholder and aria-label (batch 19 found them in the task branch; after the merge with ADR 0054 the markup uses `data-i18n-placeholder` and `data-i18n-aria-label`, so check that no literal came back), the pl aria-label ("Szukaj w tym wątku"), and that the en and pl catalogs have the same keys.

## Evidence
Code review 1 and feature review 1 of shorten-search-box-placeholder-at-xl-with-long-title, `tasks/done/shorten-search-box-placeholder-at-xl-with-long-title/reviews/`.

## Acceptance criteria
- [ ] A test fails when a literal placeholder or aria-label is in the static search box markup.
- [ ] A UI test reads the pl aria-label of the search box.
- [ ] A test fails when en and pl have different search keys (`tests/test_0054_catalog_keys.py` may already cover the parity; keep one place).

## Test plan
- Mutation check: add a literal placeholder to the markup, drop a pl key; the tests fail.

## Notes
- Non-blocking follow-up from the batch 19 reviews.

## Implementation
- Added `tests/test_0054_search_box_static_markup.py` (no browser): the `<input id="thread-search-input">` tag has no literal `placeholder=` or `aria-label=`, is bound through `data-i18n-placeholder="search.placeholder"` and `data-i18n-aria-label="search.label"`, and the en catalog holds both keys.
- Added `test_search_box_aria_label_in_polish_comes_from_the_catalog` to `tests/ui/test_0054_search_box_placeholder_fit.py` (pl aria-label "Szukaj w tym wątku"; the pl placeholder was already tested there).
- En/pl parity stays in one place: the existing `test_catalogs_have_equal_key_sets` in `tests/test_0054_catalog_keys.py`; not duplicated.
- Tests: new backend file and catalog keys file, 7 passed; UI file alone, 6 passed, 4 skipped (screenshot tests need `SEARCH_BOX_SHOTS_DIR`). Mutations on an archive copy, each run twice: literal `placeholder=` added, literal `aria-label=` added, `data-i18n-aria-label` removed, en `search.placeholder` removed (all fail the new backend tests); pl `search.label` removed (fails `test_catalogs_have_equal_key_sets` in the backend and the new UI test).
- Open questions: none. The markup already uses the data attributes after ADR 0054; no literal came back.
- Limits: the regex finds the search input by its id and a single-line tag.

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (tests only, no markup). Reports in `tasks/done/ui-test-gaps/reviews/`.
Outcome: APPROVED in round 1 (batch `ui-test-gaps`, 5 tasks). Low nit: regex relies on single-line input tag id thread-search-input; module docstring in tests/test_0054_search_box_static_markup.py.
Merge: `upgrade` merged into the branch; CSV regenerated.
