# UI review, round 3: i18n-language-switcher (commit 6088aec)

Real Chrome (`channel="chrome"`), throwaway hub on port 8743 (temp data dir, stopped by PID after the run). Widths 375, 768, 1280, 1440. Titles: "Short", "A fairly long thread title for review purposes", and an unbroken title of about 130 characters. Screenshots: `screenshots/review-ui-3-{short,long,xlong}-{375,768,1280,1440}.png`, `review-ui-3-focus-{375,1280,1440}.png`, `review-ui-3-typing-{375,768,1280,1440}.png`, `review-ui-3-{en,pl}-{375,768,1280,1440}.png`.

## Measured, OK
- Header one line at 1280 (short title): header 39 px high, search box 238 px wide, x 1026 to 1264, inside the column. At 1440: 320 px wide, one line. OK.
- Placeholder "Search this thread (press / )": text needs 179 px; the input has 188 px inner width at 1280, so it is fully readable. At 1440 and below xl it has 270 px. OK.
- Typing: "hello wor" typed and kept at all four widths (`review-ui-3-typing-*.png`). OK.
- Touch targets, switcher: 61x44 and 51x44 at 375 and 768; 61x24 and 51x24 at 1280 and 1440. Search box is 30 px high at every width (>= 44 not met at <= 768, see finding 2).
- Contrast: active white on #4f46e5 = 6.29:1; inactive #475569 on white = 7.58:1; search text #1e293b on white > 14:1. OK.
- Focus: switcher button has a 2px solid indigo outline at 375, 1280, 1440. Search input has the browser default focus ring (1px auto, #005fcc). OK.
- Switcher toggles: EN gives `html lang=en`, PL gives `lang=pl`, `aria-pressed` follows, no reload (window marker survives), at 375/768/1280/1440. OK.
- Long (spaces) title at 1280: no horizontal overflow (scrollWidth 1280); the h1 wraps to 2 lines, header grows to 65 px. Usable, but see finding 1.
- No horizontal overflow with the short and long titles at all four widths.

## Findings
1. (low) Long title at 1280 and 1440: the nowrap row squeezes the search box to its minimum, 128 px (8rem). The placeholder is cut ("Search this th"), "Hide contents" and the h1 wrap to 2 lines (`review-ui-3-long-1280.png`). Typing still works and nothing breaks; the placeholder is not fully readable in this case. Optional: shorten the placeholder or raise the minimum to about 12rem and let the h1 wrap.
2. (low, unchanged from round 2) The search box is 30 px high at 375 and 768; the principle asks 44 px at <= 768. Search is not part of this task's switcher scope; the switcher itself meets the target. Suggest a separate task.
3. (low, pre-existing cause, desktop effect is new) Unbroken-long title: the h1 is 1282 px wide. At 375 and 768 the page scrolled sideways before too (scrollWidth 1298). Now also at 1280 and 1440 the page scrolls (scrollWidth 2039) because `xl:flex-nowrap` keeps the switcher (x 1782 to 1899) and the search (x 1911 to 2039) on the same line, off screen (`review-ui-3-xlong-1280.png`; in round 2 desktop did not overflow). Report only, as agreed. Suggest `min-w-0 break-words` on the h1 in a separate task.
4. (info) English mode still shows the Polish "+ Dodaj notatkę" and "Notatka wspólna" and the English placeholder in both modes; outside the switcher scope (as round 2, finding 3).

Verdict: APPROVED
