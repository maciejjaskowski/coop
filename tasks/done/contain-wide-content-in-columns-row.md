---
ui_principle: View Utilization
adr: []
findings: []
severity: low
---

# Contain wide content in the columns row

## Problem
A very wide unbreakable table makes `#columns` scroll sideways at 375 px. Decision: the table scrolls inside its section card.

## Acceptance criteria
- [x] Decide the expected behavior (scroll inside the section, wrap, or scroll the row) and record it here. Decision: scroll inside the section content.
- [x] A UI test seeds such content and asserts that behavior.

## Test plan
- UI test at 375x800 with a section holding a very wide unbreakable table.

## Implementation
- Decision: the section content block scrolls sideways by itself; the columns row and the page do not.
- `_template/doc.html` v90 (was v88 on the branch before the merge of upgrade): `overflow-x-auto` on the `.prose` content block of a section body and of a tab pane.
- `tests/ui/test_contain_wide_content_in_columns_row.py`: 375x800, one section with a 12-cell unbreakable table. Checks the columns row and page do not overflow, the card stays inside the row, and the content block scrolls. Without the fix 2 of 3 tests fail; with it all pass.
- `agents/ui-inventory.md` section 4 (Responsiveness): wide-content note.
- Screenshots at 375, 768 and 1440 px: `tasks/review/contain-wide-content-in-columns-row/screenshots/`.

## Review
Round 1: feature APPROVED, UI APPROVED, code CHANGES REQUESTED (an unused test parameter in `wide_table_html`). The implementer fixed it in 862e1bd.
Round 2: code APPROVED by the orchestrator in a narrow re-check of the two-line test change (`review-code-2.md`). The feature and UI reviewers did not run again. The orchestrator did not re-run the tests for that re-check. Reports in `tasks/done/contain-wide-content-in-columns-row/reviews/`; screenshots in `screenshots/` (implementer) and `screenshots-ui/` (reviewer).
Merge: `upgrade` was merged into the branch. The only conflict was the `_template/doc.html` version header and changelog; both entries were kept. Template version is v90 (upgrade was at v89).
Non-blocking follow-ups:
- No test covers the tab-pane `overflow-x-auto` change. Follow-up: `add-tab-pane-overflow-test`.
- No visible scroll hint at 375 px that a wide table scrolls sideways.
- Touch targets at 768 px: non-blocking per the orchestrator, owner decision pending. The UI report is not an approval for that point.
