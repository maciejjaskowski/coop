# UI review 2: toast-focus-and-phone-wait

Branch task/toast-focus-and-phone-wait, rework commit f663962. Real Chromium, widths 1440, 1280, 768, 375, languages en and pl (8 cases).
Raw data: `screenshots-ui2/results.jsonl`; screenshots `focus-click-*`, `focus-escape-*`, `toast-*`, `textarea-*` in `screenshots-ui2/`.
v127 claim is renumbered at merge: not a finding.

## Verdict: APPROVED

## Review 1 finding 1 (focus lost after refresh): fixed
- Real time: after dismiss by close click and by Escape, `document.activeElement` was sampled every 500 ms for 9 s (3 or more state polls). It stayed on `button.resolve-toggle` of the failed section (alpha) in 16 of 16 runs, although the button element was replaced during the window (marker property lost, so the restore code did the work).
- Fake time: 8 x `clock.run_for(2500)` after each dismiss: focus stayed on the toggle in 16 of 16 runs.
- After Escape the toggle shows a 2px solid indigo outline (rgb(79,70,229)), `:focus-visible` true, in all 8 cases.

## Focus restore does not steal or disturb
- Typing "hello wor" then "x" every 1.5 s during 6 s of refreshes in `#thread-search-input`: focus stayed in the input, value "hello worxxxx" intact (8 of 8).
- Focus on the language button during 6 s of refreshes: stays there (8 of 8).
- Comment textarea (`textarea[data-compose-for]`, visible one): typed text, Escape, more typing during refreshes: focus and value ("draft yyyy") intact at 1440 and 375.

## Escape in a text field
Escape in the search input and in the comment textarea does not dismiss the toast (8 of 8 and 2 of 2). Escape with focus elsewhere still dismisses it.

## Layout, target size, contrast
- No horizontal overflow (0 px) in all 8 cases.
- Close button 24x24 at 1440/1280, 44x44 at 768 and 375.
- Text and close glyph rgb(153,27,27); on the red-50 toast fill this is 7.6:1 (same as round 1; the toast element is transparent, fill comes from the parent).
- pl text "Nie zapisano zmiany sekcji Alpha. Sekcja jest taka jak wcześniej." shown, no clipping.

## Tests
- tests/ui/test_0053_failed_save_toast_dismiss.py: 42 passed.
- tests/ui/test_landing_page_phone_width.py: 12 passed.

## Findings
1. (low, no action) After dismiss by mouse click the restored focus on the Resolve toggle has no ring (`:focus-visible` false, outline none). This is the browser heuristic for programmatic focus after a pointer click; keyboard dismiss (Escape, Enter on the close button) shows the ring. Acceptable.
2. (low, nit) The added test advances the fake clock in 10 s steps and covers the Escape path only; the real-time repro here also covered the click path and passed. Optional.
