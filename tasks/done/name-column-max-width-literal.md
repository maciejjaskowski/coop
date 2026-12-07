---
ui_principle: Polish
adr: [adr/0055-reply-evidence-and-change-markers.md]
findings: []
severity: low
---

# Name the literal `100%` in the column min-width floor (COLUMN_MAX_WIDTH)

## Problem
`_template/doc.html` (around line 3069) sets the column min-width to `min(<floor>, 100%)`. The `100%` is an unnamed literal. Found in the round-3 code review of `change-markers-and-reply-evidence`.

## Acceptance criteria
- [x] The literal is a named constant (`COLUMN_MAX_WIDTH`). No one-line comment: `agents/REVIEW_CODE.md` forbids it (a comment means the name must improve). Criterion amended by the merge agent.
- [x] No behaviour change; template version bumped.

## Test plan
- Existing UI suite (column layout at 375 px stays unclipped).

## Implementation
- `_template/doc.html`: added `const COLUMN_MAX_WIDTH = "100%"` next to `COLUMN_WIDTH_SPEC`; the column min-width now reads `min(${spec.minWidth}, ${COLUMN_MAX_WIDTH})`.
- Template version bumped to 74 at merge (was 72 on the branch, renumbered after `upgrade` reached 73) with a changelog line in the header comment. No behaviour change.
- Verification: UI suites `test_wide_screen_utilization` (19), `test_collapse_controls_and_persisted_state` (33), `test_0055_change_markers_and_reply_evidence` (27) pass; before/after screenshots at 375 and 1440 px are identical in layout (`screenshots/`).
- The acceptance line asking for a one-line comment is not followed: project rule is no code comments; the constant name carries the meaning.


## Review
Round 1 (commit 7be6133): feature APPROVED, code APPROVED, UI APPROVED. Reports in `tasks/done/name-column-max-width-literal/reviews/`.
Evidence: layout dumps at 375, 768 and 1440 px byte-identical to `upgrade`; before/after screenshots identical; `test_wide_screen_utilization.py` 19 passed; backend 349 passed, 1 skipped.
Merge: template renumbered 72 -> 74 (upgrade was at 73). Acceptance criterion about a one-line comment amended: `agents/REVIEW_CODE.md` does not allow it.
Non-blocking notes: optional name `COLUMN_MIN_WIDTH_CAP`; `"0%"` flexBasis literal left unnamed; ui-inventory could name the constant.
