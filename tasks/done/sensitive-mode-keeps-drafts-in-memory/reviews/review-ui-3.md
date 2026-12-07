# UI review, round 3: sensitive-mode-keeps-drafts-in-memory (commit 83d63df)

Verdict: APPROVED (one non-blocking suggestion, N1)

Method: Chrome via Playwright, throwaway hubs 8283 (default, mode ON) and 8284 (INTERACTIVE_DOCS_SENSITIVE=0), stopped by PID. Widths 1440, 768, 375. Screenshots `screenshots/r3-*`. No code changed, nothing staged or committed.

## F2 visible hint: FIXED
`#sensitive-note` reads "Sensitive mode: unsent text is not saved." (12 px, amber-700 on white, readable).
- Mode ON, short title and very long title (3-line title), at 1440, 768 and 375: visible, fully inside the viewport, no horizontal scroll, no overlap with the "Sensitive information" badge (it sits on its own line below the badge), the Search box or the header controls. At 375 with the long title it sits between the badge and "live - v2" (`r3-on-long-375.png`); at 1440 under the title row (`r3-on-short-1440.png`).
- Send button stays inside the viewport in all 12 cases.
- Mode OFF: the element exists but is hidden and empty in all 6 cases.
- Split pane (`/?doc=slug`, 1440): note visible inside the iframe (`r3-on-splitpane-1440.png`).
- No other header states found (the header has one layout; many tags live in the section, not the header).

## Is header placement enough for "No surprises"?
Yes, enough to approve. The line is visible without hover or touch, on every thread open and at 375. The riskiest surprise, a message that was sent and not delivered, is also covered next to the action by the red banner (round 2, F1) and the failed bubble with "copy text". What remains is the typed-but-unsent Draft lost on reload: the user sees the line when the page opens, which is the moment they decide what to type.

## N1 (low, not blocking)
In a long thread the line scrolls away: with the last of 12 sections focused it is 2200 px (1440) and 3100 px (375) above the viewport (`r3-on-scrolled-*.png`), so the user typing far down does not see it. If this proves to bite, show the same short line in the sticky thread bar or under the focused comment box. Not needed for this task.

Earlier findings: F1 fixed (round 2), F3 accepted as follow-up task `keep-drafts-across-thread-switch-in-sensitive-mode`.
