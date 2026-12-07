---
ui_principle: View Utilization
adr: []
findings: []
severity: low
priority: P2
---

# Add a test for overflow-x-auto on the tab pane content

## Problem
The `.prose` block of a tab pane has `overflow-x-auto` (template v90), but no test covers it. Only the section body has a test.

## Evidence
- Code review of contain-wide-content-in-columns-row (non-blocking).

## Acceptance criteria
- [ ] A UI test at 375 px shows a wide table in a tab pane scrolls inside the pane.
- [ ] The test fails when the tab pane class is removed.

## Test plan
- UI test in tests/ui/test_contain_wide_content_in_columns_row.py.

## Implementation
- Test file: `tests/ui/test_contain_wide_content_in_columns_row.py` only. New fixture `opened_in_tab_pane` seeds a doc and writes one tab with a wide table into `state.json` (same real-file approach as `test_0051_section_tab_titles_and_ids.py`). New test `test_wide_table_scrolls_inside_the_tab_pane_content` at 375 px checks the pane `.prose` has `overflow-x: auto`, its content is wider than its box, and the page has no sideways scroll.
- Tests run: file passed 3 times in a row (4 passed each). Mutation on a copy: removing `overflow-x-auto` from the tab pane `.prose` (`_template/doc.html` line 3027) fails only the new test (2/2 runs); the section-body tests stay green.
- Limits: the pane is the only tab, so it is active by default; switching tabs is not covered here.

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (test only). No findings; no rework. Batch `ui-test-hardening` (four tasks, one branch). The reviewer reports were not found on disk at merge time, so `tasks/done/ui-test-hardening/reviews/` holds no report files.
Merge: `upgrade` merged into the branch with no conflicts. No template change, so no version renumber.
