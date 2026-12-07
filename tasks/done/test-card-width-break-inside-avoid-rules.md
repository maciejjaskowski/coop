---
ui_principle: View Utilization
adr: []
findings: []
severity: low
priority: P2
---

# Test card width break inside avoid rules

## Problem
Deleting the `break-inside: avoid` rules for p, ul, ol, blockquote, pre and li in the two-column prose leaves all 14 tests green.

## Evidence
- Feature review 2 of use-card-width-beside-prose-at-wide-screens, finding 4 (non-blocking).

## Acceptance criteria
- [ ] A UI test with a paragraph that would straddle the column break asserts it stays whole in one column.
- [ ] Deleting the break-inside rules makes the test fail.

## Test plan
- Run the affected test file alone; backend `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`.

## Implementation
- Added: `test_block_that_would_straddle_the_column_break_stays_whole_in_one_column` (p, blockquote, ul, ol) in `tests/ui/test_use_card_width_beside_prose.py`. At 1920x1080 it renders five equal blocks of one tag, so the balanced column break falls inside a block; it asserts two columns and that every block has exactly one client rect (not fragmented).
- Tests: that file alone, 18 passed. Mutation (archive copy): deleting both `break-inside: avoid` rules in `_template/doc.html` makes all four cases fail, twice.
- Open questions: the `pre` and `li` parts of the rules are not separately observable. `pre` has `column-span: all` in the two-column prose, so it never sits in a column. `li` always has a `ul`, `ol` or `blockquote` parent that has its own avoid rule. Deleting only the `li` rule is an equivalent mutant. Should the `pre` and `li` selectors be removed from the CSS in a product task?
- Limits: uses the Chromium client-rect fragment count per block.

## Review
Round 1: feature APPROVED, code APPROVED, UI N/A (tests only, no markup). Reports in `tasks/done/ui-test-gaps/reviews/`.
Outcome: APPROVED in round 1 (batch `ui-test-gaps`, 5 tasks). Low nit: `pre`/`li` break-inside selectors are untestable.
Merge: `upgrade` merged into the branch; CSV regenerated.
