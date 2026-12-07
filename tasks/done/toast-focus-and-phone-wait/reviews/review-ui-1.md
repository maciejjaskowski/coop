# UI review 1: toast-focus-and-phone-wait

Branch task/toast-focus-and-phone-wait (40f85d4, 1d0fecc). Real Chromium, widths 1440, 1280, 768, 375, languages en and pl.
Raw data: `screenshots-ui1/results.jsonl` (per width and language), `screenshots-ui1/repro.txt` (focus loss repro), screenshots `toast-*` and `after-escape-*` in `screenshots-ui1/`.
The template version v127 claim is expected to be renumbered at merge: not a finding.

## Verdict: CHANGES REQUESTED

## Checks that hold (all 8 width x language cases)
- Toast visible at bottom left; no horizontal overflow (scrollWidth - clientWidth = 0 everywhere).
- Close button: 24x24 at 1440/1280; 44x44 at 768 and 375. Meets the touch target principle.
- Contrast text and close glyph: rgb(153,27,27) on rgb(254,242,242) = 7.6:1 (needs 4.5:1).
- pl text "Nie zapisano zmiany sekcji Alpha. Sekcja jest taka jak wcześniej." contains the title.
- Hover holds the timer (20 s), timer restarts and removes the toast after 8 s on mouseleave.
- Focus on the close button holds the timer for 20 s.
- Escape removes the toast; close click removes it. Immediately after, the Resolve toggle of the section has focus and a visible 2px indigo outline (:focus-visible true).
- tests/ui/test_0053_failed_save_toast_dismiss.py: 36 passed, twice. tests/ui/test_landing_page_phone_width.py: 12 passed, twice.

## Findings

1. (medium) Focus on the Resolve toggle does not survive the next re-render. After Escape (or close click) focus is on `button.resolve-toggle`, but in about 8 of 12 repro runs (1280 and 768, en and pl) `document.activeElement` is BODY again after the next 3 s of page clock, and after 500 ms real time in 10 of 12. The section DOM is rebuilt by the periodic state refresh and the button element is replaced. Result: the focus ring disappears and a keyboard user starts again at the top of the page, which defeats acceptance criterion 1 in practice. The new tests only check focus right after the dismiss, so they do not catch it. See `screenshots-ui1/after-escape-pl-1280.png` (no focus ring) and `repro.txt`. Request: keep focus across re-render (restore focus to `[data-section-id=...] button.resolve-toggle` after render, or avoid replacing an unchanged section), and add a test that advances the clock after dismiss and asserts focus is still on the toggle. The same caveat applies to a faked clock: the repro uses `page.clock.run_for`, which fires queued poll timers in one burst, so the real delay until loss is the poll interval.

2. (low) Resolve toggle height is 24 px at desktop and 44 px at 768 and 375 (measured on the focused toggle): fine, no action. Noted only to show it was measured.

3. (low, nit) The task file says "no screenshots". Screenshots now exist in `screenshots-ui1/`; the author may link them.
