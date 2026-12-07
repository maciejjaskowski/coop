# UI review, round 2: i18n-language-switcher (commit b392506)

Real Chromium, throwaway hub on port 8731 (temp data dir), widths 1440, 1280, 768, 375, both languages, three titles: short ("Short"), long ("A fairly long thread title for review purposes"), very long unbroken (about 90 letters, no spaces). Screenshots: `screenshots/review-ui-2-{short,long,xlong}-{1440,1280,768,375}-{en,pl}.png`, `review-ui-2-scrolled-{1440,1280,768,375}.png`, `review-ui-2-focus-{1440,1280,768,375}.png`.

## Round 1 finding 1: fixed
- Bar title at 375 px with the long title: 114 px wide (was 34 px). It reads "A fairly long th..." plus the section name. The full title shows in the page `<h1>` at the top. Short title: full (37 px). At 768 and up: full (296 px). OK.

## Measured, all OK
- Touch targets: 44 px high, 51 to 61 px wide at 768 and 375. 24 px high at 1280 and 1440. OK.
- Contrast: active 6.29:1, inactive 7.58:1 (both languages). OK.
- Focus: 2px solid indigo outline visible. Tab reaches the switcher (3 tabs at <= 768, 18 at desktop) and Enter selects Polski. OK.
- `aria-pressed` is correct in both states, `html lang` follows the language. OK.
- Switch EN to PL: no reload (window marker survives), old comment time "Mar 1 15:32" becomes "1 mar 15:32". Same with keyboard Enter. OK.
- Header row at 375 with the long title: the title wraps in 2 lines, the switcher sits under "live - v1", the search is on its own row. No bad wrap. Header grows from 87 px (short) to 147 px (long); this is normal wrap.
- Sticky bar: still 56 px high and sticky. No page errors.

## Findings
1. (info) Switcher is not visible when the user scrolls down. It is in the page header, not in the sticky bar (`swVisibleAfterScroll` false at every width). I judge this OK for "at first glance": language is a rare, set-once choice (also saved in localStorage and read from the browser language). The sticky bar must answer thread and section; it does that better now. No change needed.
2. (low, not caused by this task) Very long title with no spaces: page scrolls sideways at 768 and 375 (`scrollWidth` 987 vs 768 or 375). The cause is the unchanged `<h1>` (see `review-ui-2-xlong-375-en.png`, h1 is cut at the screen edge). It happened before this change too. The switcher itself stays inside the screen (right edge 193 px). Suggest a separate task: `break-words` or `min-w-0` on the h1.
3. (info) In English, the "+ Dodaj notatkę" link shows Polish text. It is outside the switcher scope; may be a later i18n task.
4. (info) 768 px: the task uses a 768px media query, so 768 gets 44 px targets (measured 44). The open owner decision on exactly 768 does not change this result.

Verdict: APPROVED
