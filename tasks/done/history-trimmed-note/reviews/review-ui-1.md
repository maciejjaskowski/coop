# UI review 1: history-trimmed-note (commit a1a4594)

Verdict: APPROVED

Method: throwaway pytest (not committed) reusing tests/ui/conftest.py hub fixtures, Chromium via Playwright, viewports 1440x900 and 375x800. History seeded with 3 versions and max_entries=3 (note expected), max_entries=4 (no note), fetch failed with HTTP 500, and fetch delayed 3 s.
Screenshots (screenshots/): ui1-shown-1440.png, ui1-shown-375.png, ui1-hidden-1440.png, ui1-hidden-375.png, ui1-fetch-failed-1440.png, ui1-fetch-failed-375.png, ui1-before-fetch-1440.png, ui1-before-fetch-375.png.

## Checks
- Note shows: "Older versions may have been removed." sits directly under the "Previous versions (3)" summary, above the diff box. Reads at first glance at 1440 and 375 (wraps to 2 lines at 375; no horizontal overflow: scrollWidth == clientWidth).
- Note hidden below the limit (4 > 3 kept): count 0 at both widths.
- Failed fetch (HTTP 500): no note, no page error, no "error" text in the page, history list still works. Retry is allowed on next render (requested flag reset).
- Contrast: text rgb(100,116,139) (slate-500) on white, 12 px. Ratio about 4.76:1, passes WCAG AA for normal text. Same colour as the summary line.
- Layout shift: when history is already open and the limit fetch is still pending, the note appears and pushes the diff box and rows down by 24 px at 1440 and 40 px at 375. Measured with a 3 s fetch delay. It happens at most once per page load (limit cached), and the fetch starts at render, before the user normally opens the details, so the shift is normally not visible. Non-blocking.
- Performance: one extra GET per page load, not per open or per thread switch. The open action adds no request.

## Principles
- View utilization, At first glance, Compression, Experimentation: OK / not affected.
- No lost content: improved (tells the user versions may be gone).
- No surprises: note can appear without user action inside an open details; shift quantified above, minor.
- Simple verification, No ghosting, No lost communication, Clean slate: not affected.
- Performance: OK, see above.
- Touch target: the note is not interactive, so no new target. Existing controls in the history view are below the minimum (pre-existing, not from this commit): summary 1030x16 at 1440 and 221x16 at 375; checkboxes 13x13 at both widths; "compare with current" buttons 121x16 at 1440 and 68x32 at 375. Candidate for a separate task. Not blocking.

## Findings
1. (minor, non-blocking) 24 px (1440) / 40 px (375) layout shift when the note arrives after the async fetch while history is open.
2. (pre-existing, non-blocking) History view touch targets listed above.
