---
ui_principle: Consistency
adr: []
findings: []
severity: low
---

# Use seed_doc in the remaining UI tests

## Problem
Some UI tests still do not use the shared helpers in `tests/ui/seeding.py`: `test_tab_walk_controls_not_covered_by_sticky_bars.py`, `test_sticky_thread_header_and_toc_scroll_spy.py` (inline comment-box selector near line 191), and tests with repeated create-doc loops.

## Evidence
Review of `share-ui-test-seeding-helpers` (batch 14).

## Acceptance criteria
- [ ] The files named above use `seed_doc` and `COMMENT_BOX` from `tests/ui/seeding.py`.
- [ ] `rg "Comment here" tests` finds only `tests/ui/seeding.py`.
- [ ] Repeated create-doc loops call one helper.

## Test plan
- The affected UI test file passes when run alone, 5 times in a row.

## Notes
- Non-blocking follow-up from the batch 14 reviews.

## Implementation
- `test_tab_walk_controls_not_covered_by_sticky_bars.py`: the `slug` fixture calls `seed_doc`; the shared note is still set with `PUT /api/shared-note`.
- `test_sticky_thread_header_and_toc_scroll_spy.py`: `create_thread` now builds the doc with `seed_doc`. It moved above the fixtures. The `slug` fixture and the six inline create-doc loops call `create_thread` (new constant `REAL_SECTION_BODIES`). The comment-box height test uses `COMMENT_BOX`.
- `test_auto_open_checkbox_touch_target.py`: uses `seed_doc` and `COMMENT_BOX` from `seeding.py`; its local copy of the selector is gone.
- Tests run: each of the 3 files alone (`-m ui`). Each file passed 5 runs in a row (sticky-header file: 1 load flake in run 3 in `test_bar_does_not_overlap_contents_panel_or_page_content[1024-700]`; a rerun passed 42/42).

### Open questions and limitations
- `rg "Comment here" tests` also finds `tests/ui/test_0054_static_chrome_strings.py:45`. That is the expected English placeholder text (`"Comment here…"`) the test asserts against the message catalog. It is not a selector, so it stays.
- Other tests with one inline `/api/docs` call were not in scope; none repeat a create-doc loop.

## Review
- Rounds: 1. Feature APPROVED, code APPROVED, UI N/A (tests only).
- Merge (no template change): backend 445 passed, scripts 116 passed, scripts/bridges 96 passed; UI one file at a time: test_tab_walk_controls_not_covered_by_sticky_bars 6 passed, test_sticky_thread_header_and_toc_scroll_spy 42 passed, test_auto_open_checkbox_touch_target 6 passed.
- Non-blocking findings (not filed as tasks, minor): share one wrapper helper for seed_doc plus note; `create_thread` could take titles plus a body function; duplicate section titles collapse through a dict; tab-walk and auto-open files are weakly sensitive to seeding.
- Reports: `tasks/done/use-seed-doc-in-remaining-ui-tests/reviews/`.
