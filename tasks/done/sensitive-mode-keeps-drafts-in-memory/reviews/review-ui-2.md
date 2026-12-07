# UI review, round 2: sensitive-mode-keeps-drafts-in-memory (rework commit b2d7f58)

Verdict: CHANGES REQUESTED (one medium item, F2)

Method: Chrome via Playwright, throwaway hubs 8273 (default, mode ON) and 8274 (INTERACTIVE_DOCS_SENSITIVE=0), fresh data dirs, 1440x900 and 375x800. Hubs stopped by PID. Screenshots `screenshots/r2-*`. I changed no code and staged or committed nothing.

## F1 failed-send banner: FIXED
- Mode ON (both widths): "Sending failed. 1 message is not sent yet; kept only in this tab and not saved. It is lost if you reload or close this page. Use copy text to keep it. Retrying automatically." Clear and correct. At 375 it wraps to 4 lines and stays readable (`r2-on-375-1-banner.png`).
- Mode OFF: old text, "saved in this browser, retrying automatically" (`r2-off-*-1-banner.png`).
- "retry now" and "copy text" are visible in the failed bubble in both modes and both widths (`r2-*-2-bubble.png`).

## Preferences survive reload in mode ON: CONFIRMED
In mode ON, localStorage after the test holds only `interactive-doc-collapse:*`, `interactive-doc-change-viewed:*` and `coop.collapse.autoOpenOnReply`. There is no Draft or Outbox key. Auto-open stayed checked after reload. Change-viewed and collapse keys persist as in mode OFF. This fixes a real regression of round 1: the first version also moved these preferences into memory because they share `readStoredJson`. I did not drive the reply-fold key by hand (needs an agent reply); I checked in code that `REPLY_FOLD_KEY` now uses `readStoredJson`/`writeStoredJson` (localStorage) again.

## F2 badge tooltip: NOT ENOUGH, visible hint needed
The tooltip text is good (`SENSITIVE_BADGE_HINT`) and appears on hover on desktop (`r2-on-1440-0-badge.png`). But a `title` is hover-only. It does not show on touch (375 px is the phone case), and a keyboard user cannot reach it (the badge is a plain span). REVIEW_UI.md "No surprises" asks that the user can see what happens to what he writes; the only cue at 375 is the label "Sensitive information", which says nothing about drafts. The unsent-message case is now covered visibly by the banner (F1), but the typed Draft vanishing on reload has no visible cue. Required, small: show one short visible line when mode is ON, for example under the thread title or next to the first comment box: "Sensitive mode: unsent text is not saved." Keep the tooltip as extra. Add a UI assertion that the line is visible at 375.

## F3 thread-switch limit: ACCEPTED
The tooltip states the limit ("...or switch to another thread"), and follow-up task `keep-drafts-across-thread-switch-in-sensitive-mode.md` exists with clear acceptance criteria and the parent-window idea. Fine as a follow-up. When it lands, update the tooltip as the task says.
