---
ui_principle: Polish
adr: [adr/0055-reply-evidence-and-change-markers.md]
findings: []
severity: low
---

# Optional: re-prove three round-1 UI tests against the final commit

## Problem
In `change-markers-and-reply-evidence`, three round-1 UI tests (dropdown " (updated)" suffix, diff paragraph spacing, AA contrast of inert evidence text) were proven to fail without the fix, but not re-proven against the final commit after the round-2 layout change. The tests pass today (27 passed after merge).

## Acceptance criteria
- [x] Each of the three tests is shown to fail when its fix is reverted on the current `upgrade` head.

## Notes
- Low priority, optional.

## Implementation
No code change. On the current `upgrade` head (a32a47b), each fix was reverted in `_template/doc.html` in turn, the matching test run in `tests/ui/test_0055_change_markers_and_reply_evidence.py`, then the revert undone with `git checkout`.

| Test | Reverted fix | Result with revert | Result without |
|---|---|---|---|
| `test_contents_dropdown_marks_changed_section_below_xl_adr_0055` | `#toc-select` option no longer uses `toc.select_updated` (" (updated)") | failed | passed |
| `test_diff_keeps_paragraphs_apart_adr_0055` | `htmlToText` no longer appends a space after block elements | failed | passed |
| `test_inert_evidence_text_has_aa_contrast_adr_0055` | `--evidence-text-fg` changed from #475569 to #94a3b8 | failed | passed |

## Review
Round 1: feature APPROVED, code APPROVED, UI APPROVED (N/A, test-only re-proof). No round 2. Reports in `tasks/done/reprove-round-1-ui-tests-on-final-commit/reviews/`.
Merge: `upgrade` merged into the branch with no conflicts. No template change, so no version renumber.
Notes: the feature reviewer re-proved all three tests on a `git archive` copy of 8ed17fd; each fails with its fix reverted and passes without it. The dropdown test fails by a 15 s `wait_for_function` timeout, not an assertion message; that is still a valid failure.
