# UI review round 1: fix-send-button-clipped-at-375

Commit d5e1fd2, branch task/fix-send-button-clipped-at-375. Reviewer: UI reviewer.

## Verdict: APPROVED

The task changes only tests and task notes (no template change). The clipping is already fixed by 65db335. The new tests and a manual check confirm the fix.

## Method
- Throwaway hub on port 8212 with temp `INTERACTIVE_DOCS_DATA=/tmp/claude/r1data`. Stopped by PID. Port 8212 now returns no answer.
- Seeded doc: long title, 5 sections with long section titles, 300-char `pre`, a table with 160-char unbreakable cells, long paragraphs.
- Chrome via Playwright at 375, 768 and 1440 px wide (800 px high). "Expand all" used so all comment boxes show. 1 column, then 2 columns (add-column-right with a name).
- New UI test file run alone (outside the sandbox, because Chrome cannot start inside it; the venv has no playwright, so `/tmp/claude/pw` site-packages were added to PYTHONPATH): `-m ui tests/ui/test_send_button_visible_at_375.py -rs` gives 3 passed, 0 skipped.

## Measurements (7 visible Send buttons per page)
| Width | Send right edge | Page scrollWidth / clientWidth | Column 1 span | Send size |
|---|---|---|---|---|
| 375 | 298 (of 375) | 375 / 375 | 56-319 | 66x38 |
| 768 | 691 (of 768) | 768 / 768 | 56-712 | 66x38 |
| 1440 | 1363 (of 1440) | 1440 / 1440 | 312-1384 | 66x38 |

- Send fully visible and inside the viewport at all three widths, in every comment box. No page-level horizontal overflow.
- 2 columns: at 375 the second column sits at 335-598, so it is reached by scrolling the `#columns` row sideways (known and documented limitation). The page itself does not overflow (375/375). At 768 each column is 352 px wide; at 1440, 528 px. Send in column 1 stays at the same position relative to its column. The add-column buttons stay at the row edges.
- 768 and 1440 layouts look unchanged (no code change in this commit).

## Notes (not blocking)
1. A very wide unbreakable table (160-char cells) makes the `#columns` row scroll sideways inside the page (row scrollWidth 1112 vs 263 at 375). The page does not overflow and Send stays visible. The new test `test_columns_row_does_not_scroll_horizontally` uses only simple content, so it does not cover this case. Implementation notes say the wide-table check was done manually; I agree about the page, but the row does scroll in that case. Content-driven, not a regression.
2. Send button is 66x38 px, below the 44 px touch-target height. Not part of this task's acceptance criteria and unchanged by it. Suggest a follow-up (for example `min-h-[44px]` on small screens).
3. At 375 the side rails and padding leave a 263 px column; View Utilization could be improved, out of scope.

## Screenshots (tasks/review/fix-send-button-clipped-at-375/screenshots/)
- r1-375-1col.png, r1-375-1col-send.png, r1-375-2col.png, r1-375-2col-send.png
- r1-768-1col.png, r1-768-1col-send.png, r1-768-2col.png, r1-768-2col-send.png
- r1-1440-1col.png, r1-1440-1col-send.png, r1-1440-2col.png, r1-1440-2col-send.png
