# UI review 1: remove-sent-stale-time-limit (commit 2ae1f0e)

Verdict: **CHANGES REQUESTED**

Method: real Chrome via Playwright, throwaway hub on port 8923 with a temp data dir, 1440/768/375 px, en and pl (18 runs).
Screenshots: `review-ui-1/screenshots/` (fresh-sent-*, old-sent-*, switch-to-*, landed-*, failed-*).

## What works (verified)
- Fresh sent entry: "sent, waiting to be read", no buttons, in all 6 combinations.
- Entry stored 1 year ago, after reload: still `sent`; 0 `[data-send-status=stale]`, text "not read by the agent yet" absent, 0 buttons inside sent entries.
- Sent entry lands in state.json: it disappears (2 sent -> 1) within 15 s in all 6 runs.
- Language switch while entries are sent: entries stay `sent`; the date re-localises ("Jan 1" <-> "1 sty").
- Failed entry: "not sent, will retry", "retry now" and "copy text" show; "retry now" worked and led to `sent` in all 6 runs; the red banner shows.
- No horizontal overflow (scrollWidth - clientWidth = 0) in all runs. No console errors except the one that I caused (aborted POST).
- Visible focus on "retry now": 1px auto outline (Chrome default), visible but thin.

## Findings
1. **Sent label fails contrast (4.5:1).** `text-amber-600` (#d97706) at 10px bold on white, inside a bubble with `opacity-70`, is about 3:1 or lower. The change makes this the only status text of a long-lived state (it can now show for days), so it is now more important. Use at least amber-800/amber-700 text and do not fade the label with the bubble (apply the opacity to the body only, or drop it for `sent`). File: `_template/doc.html`, `pendingStatusHtml` and the `bubble` class list.
2. **Sent wording is English-only in pl.** In pl mode the label still reads "sent, waiting to be read" (screenshots `old-sent-pl-*.png`); the same holds for "sending…", "not sent, will retry", "retry now", "copy text". Pre-existing, but the sent state is now permanent, so a Polish user sees English text for as long as the agent has not read it. Put the strings in MESSAGE_CATALOGS (ADR 0054) or record an owner decision to defer it.
3. **Touch targets of "retry now" and "copy text" are 52x20 and 51x20 px at 768 and 375 px**; the requirement is at least 44 px at <=768 px. The removed stale buttons had `max-md:min-h-11`, the failed ones never had it. Pre-existing, but this task says failed entries must keep working actions, and the review asks for 44 px. Add `max-md:min-h-11 max-md:min-w-11` (or the `--touch-target-phone` variable) to both buttons.
4. **Wording clarity (judgement).** "sent, waiting to be read" is clear enough for a user: it says the hub has the text and that the agent has not read it. It no longer says "by the agent", so a first-time user may ask who must read it. Suggest "sent, waiting for the agent to read it" (fits at 375 px, the label wraps under the header). Non-blocking. Because an entry can now stay in this state for ever, the user also gets no sign that the agent may be dead; the No ghosting principle is covered by the separate agent-state indicator, so no action here.
5. **Focus ring is the thin Chrome default** on "retry now" and "copy text" (no `focus-visible` class, unlike the removed stale buttons, which had a 2px red outline). Non-blocking; add `focus-visible:outline-2` for consistency.

## Not a finding
- 404/ERR_FAILED console lines in my first runs came from my harness (unresolved temp path, aborted POST), not from the page.
