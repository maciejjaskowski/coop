# UI review 1: dismiss-failed-save-toast-for-resolve-toggle (commit 8d52485)

Real Chrome through Playwright, throwaway hub on a free port, widths 375/768/1440, languages en and pl, failed save forced with a 500 route. Task screenshots are in `tasks/review/dismiss-failed-save-toast-for-resolve-toggle/screenshots/`.

Verified OK:
- Failed save shows the toast with a close button at all widths. No horizontal overflow (scrollWidth equals viewport width at 375, 768, 1440). Toast box stays inside the viewport (16 px to 359 px at 375).
- Close click removes it. Enter and Space on the focused button remove it. Auto-dismiss: present at 7.9 s, gone at 8.1 s. Next Resolve click clears it. A new failure restarts the timer.
- Contrast red-800 (153,27,27) on red-50 (254,242,242) is 7.60:1 (AA and AAA pass). Button text uses the same colour.
- Close button size: 44x44 at 375 and at 768, 24x24 at 1440. Meets the principle. The exactly-768 px decision stays with the owner (non-blocking).
- The text part of the toast takes no clicks (elementFromPoint at the text returns the page below). Only the button takes clicks.
- Languages: pl gives aria-label "Zamknij", en gives "Dismiss". `role=status` kept.

Findings (all non-blocking):
1. Focus after dismiss: after click, Enter or Space, `document.activeElement` is BODY. A keyboard user loses position. Suggest returning focus to the Resolve toggle (`showSectionResolved` already focuses it).
2. Message text stays English in pl: "Alpha was not saved. The section is as before." is hardcoded (`RESOLVE_SAVE_FAILED_SUFFIX`) while the button label is Polish. Suggest a catalog key with a title placeholder.
3. Escape does not dismiss the toast. Optional.
4. The 8 s timer cannot be paused (hover or focus). Optional.
5. Template version mismatches ignored as instructed.

No blocking UI finding.

APPROVED
