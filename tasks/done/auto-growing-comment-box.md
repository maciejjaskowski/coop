---
ui_principle: No surprises
adr: []
findings: [A-07]
severity: high
---

# Auto-growing comment box

## Problem
The comment box stays 56 px high. With 25 lines typed, only about 2 to 3 lines are visible (scrollHeight 516 against 56). The user cannot see what they write or check it before sending, so errors go to the agent unseen.

## Evidence
- A-07: tasks/review_ui/screenshots/a-longtext-1280x720.png

## Acceptance criteria
- [x] The box grows with the text, one line at a time, up to a large max height (at least 60% of the viewport height), then it scrolls inside.
- [x] With 25 lines at 1280x720, all 25 lines are visible, or the box is at max height and scrolls.
- [x] The box shrinks again when the text is deleted or after send, back to the 56 px minimum.
- [x] Growing does not move the page under the cursor (no jump of the scroll position).
- [x] Pasting an image or long text (ADR 0037 attachments) still works.

## Test plan
- UI suite: Playwright types 25 lines, asserts clientHeight >= scrollHeight (or equals the max), then clears and asserts 56 px.
- Check that a draft restored after reload (persist-drafts-across-reload) gets the right height.

## Notes
- Product owner decision: max height value. The review suggests "large"; 60% of viewport is a proposal.

## Implementation
- `_template/doc.html` (template version 46 -> 47): the comment box (`Comment here…`) now has `data-autogrow` and `oninput="autoGrowCommentBox(this)"`. `autoGrowCommentBox` grows the box to fit its text, capped at `COMMENT_BOX_MAX_VIEWPORT_FRACTION` (0.6) of the viewport height, then scrolls inside. It clears the inline height when the text fits, so the box returns to its natural 56 px minimum. It saves and restores the page scroll position around the resize. `restoreFieldValues()` regrows a restored draft, and `submitComment()` shrinks the box after send.
- `tests/ui/test_auto_growing_comment_box.py`: Playwright UI test. It skips when Playwright is missing, grows with 25 lines, checks the height cap, then checks the 56 px minimum after clearing.
- Decisions for the product owner: max height is 60% of the viewport (the proposal). Only the main comment box grows. The other textareas (subthread message, section purpose) are unchanged. No ADR needed and no backend or API change.
- Tests in `tests/ui/test_auto_growing_comment_box.py` (marker `ui`, registered in `pytest.ini`) cover: 25 lines at 1280x720 capped at the fraction and scrolling inside, a few lines fully visible, shrink on delete, page scroll unchanged while typing, shrink after send (Ctrl+Enter), and an unsent draft keeping its height after the section is rebuilt. Not covered: draft restore after a full reload (persist-drafts-across-reload not implemented), image paste, and whether the scrollTo in autoGrowCommentBox fights the focus restore in restoreFieldValues.
- Verified: `.venv/bin/python -m pytest -q` gives 221 passed, 1 skipped (the UI test, which passes with Playwright on PYTHONPATH, about 2.5 s because it starts a browser, so it exceeds the 0.1 s speed budget). Real browser on a hub on port 8203: at 1440x900 the 25 lines are all visible (516/516). At 1280x720 the box stops at the 60% cap (430 px client) and scrolls inside. Typing one line adds 20 px per line and scrollY stays unchanged. Clearing returns to 56 px. A draft kept across a poll re-render keeps its height. Not verified: reload restore (persist-drafts-across-reload is not implemented yet).
- Screenshots: `tasks/review/auto-growing-comment-box/{before,after}-{1440x900,1280x720}.png`.

## Review

- Feature reviewer: approved.
- Code reviewer: approved.
- UI reviewer: approved.
- Merge commit: fa14506.

### Follow-ups

- The Send button stretches to the full height of a grown comment box. Add `items-start` (`_template/doc.html`, about line 775).
- A collapsed section opens again after reload (hash of innerHTML mismatch in `applyCollapse`, pre-existing). It belongs to `collapse-controls-and-persisted-state`.
