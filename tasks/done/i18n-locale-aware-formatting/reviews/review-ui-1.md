# UI review 1: i18n-locale-aware-formatting (commit 25068a7)

Verdict: APPROVED

Method: ad-hoc Playwright run on a copy of the commit (hub fixture). A doc with two comments ("yesterday" and an old one) and a forced metrics payload (1 234 567 tokens, 1500 ms ack, 850 ms final), in en and pl, at 1440, 1280, 768, 375 px. Screenshots: `screenshots-ui1/{en,pl}-{1440,1280,768,375}.png`. Comment bubbles are visible in them.

Results (identical at all four widths):
- No horizontal overflow (scrollWidth - clientWidth = 0); no console errors and no page errors.
- Polish metrics: "1,5 s/850 ms · 1 234 567 tok." (U+00A0 groups). English: "1.5s/850ms · 1,234,567tok".
- Polish comment times: "wczoraj 15:32", "1 mar 15:32". English: "yesterday 15:32", "Mar 1 15:32" (local time zone).
- Age: pl "2 godz. 05 min", en "2h05".
- Bubble header fits at 375 px; no truncation of times.

Findings (non-blocking):
1. At 375 px the metrics panel sits in the collapsed contents area, so the Polish metrics line was checked by text only there; at 1440 it shows in the sidebar and fits ("1,5 s/850 ms · 1 234 567 tok." on one line, trailing "…" is existing UI).
2. Touch targets, performance and other principles are not changed by this task; not re-measured.
