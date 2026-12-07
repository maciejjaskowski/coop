# UI review, round 1: show-failed-save-message-for-resolve-toggle

Commit ef8a92b, against `agents/REVIEW_UI.md`. Method: throwaway pytest in $TMPDIR (repo `tests/ui` conftest hub fixture, `/tmp/claude/pw/bin/python`), thread with 12 sections, failing PUT (500), click Resolve on section 10 after scrolling to it. Widths 375, 768, 1440. All 4 implementer screenshots viewed. Reviewer screenshot: `screenshots/reviewer-probe-375.png`.

## Measured
| Check | 375 | 768 | 1440 |
|---|---|---|---|
| Message top in viewport after failure (px) | -2681 | -2243 | -2075 |
| Visible without scrolling | NO | NO | NO |
| role | status | status | status |
| Text colour / background | #b91c1c on #f8fafc, about 6:1, passes AA | same | same |
| Font size | 12px | 12px | 12px |
| Focus after revert | Resolve button of the section | same | same |
| Message after a poll re-render | kept | kept | kept |

## Principle: No lost communication
Implementer screenshots (section Alpha, top of page) show the message in red above the column, with the section name. It is readable and the revert is clear. But that is the best case: the section is on screen together with the message.

## Findings
1. (blocking) Message not visible when the section is far down. It is a non-sticky block above `#columns`, and the sticky bars (thread bar, pinned note) do not include it. A user who resolves a section below the first screen sees the button flip back and no message, so the lost-communication problem stays for most real threads (long threads are the normal case). Fix options: put the message next to the failed section's button or title; or a fixed status bar below the thread bar (respect `--sticky-clearance`); or `scrollIntoView` of the message. Add a UI test with a section below the fold that asserts the message is inside the viewport.
2. (minor) Layout shift. The message appears above `#columns` and pushes the page by about 24 px (see 375 after vs before screenshots: Alpha moves from y=577 to y=602); it disappears again on the next click, shifting the content back under the pointer. Reserve space or place the message so that it does not move the content (resolved together with finding 1 if the message is placed in the section or in a fixed bar).
3. (minor) Text is 12px (text-xs), low emphasis for an error that tells the user the action failed. Consider 14px and an icon or the "Not saved" word first so a user scanning sees it.
4. (note) After a poll re-render the focus moves to body (activeElement is body, not the Resolve button). The focus restore happens only at click and at revert, so the keyboard user loses place when a poll arrives. Likely older behaviour of `render()`, not caused by this task.
5. (ok) Contrast, role=status (live region exists at load and is empty, so the text update is announced), keyboard reach (focus stays on the button), 375 wrapping of the message (single line fits).

Verdict: CHANGES REQUESTED
