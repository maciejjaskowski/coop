# UI review 1: shorten-search-box-placeholder-at-xl-with-long-title (commit c854052)

Verdict: APPROVED (2 non-blocking follow-ups).

Method: throwaway hub (uvicorn, free port, temp data dir), doc titled with ~270 chars, Chromium via Playwright, en and pl via `interactive-doc-lang`. Screenshots: `screenshots/review-{en,pl}-{375,768,1280,1440}.png` (full page), `screenshots/focus-{en,pl}-{w}.png` (search box focused). I viewed review-pl-1280 and review-en-375.

| width | lang | placeholder | text px | input inner px | box w x h | right edge / viewport | h-scroll |
|---|---|---|---|---|---|---|---|
| 375 | en | Search (/) | 63.2 | 294 | 320 x 44 | 359/375 | 0 |
| 768 | en | Search (/) | 63.2 | 294 | 320 x 30 | 752/768 | 0 |
| 1280 | en | Search (/) | 63.2 | 102 | 128 x 30 | 1264/1280 | 0 |
| 1440 | en | Search (/) | 63.2 | 102 | 128 x 30 | 1424/1440 | 0 |
| 375 | pl | Szukaj (/) | 60.6 | 294 | 320 x 44 | 359/375 | 0 |
| 768 | pl | Szukaj (/) | 60.6 | 294 | 320 x 30 | 752/768 | 0 |
| 1280 | pl | Szukaj (/) | 60.6 | 102 | 128 x 30 | 1264/1280 | 0 |
| 1440 | pl | Szukaj (/) | 60.6 | 102 | 128 x 30 | 1424/1440 | 0 |

aria-label: en "Search this thread", pl "Szukaj w wątku". Both set.

## Checks
- Placeholder fully visible: PASS at all widths and both languages (text 61-63 px in 102 px inner at xl).
- No overflow: PASS. No horizontal scroll, box inside viewport. Long title wraps in the heading; box keeps 128 px.
- Touch target below 768: PASS at 375 (44 px high, 320 wide).
- Touch target at exactly 768: 30 px high. Known, non-blocking, owner fixes later. Noted only.
- Desktop target (>=24 px): PASS, 128 x 30.
- Focus visible: PASS, 1px auto outline rgb(0,95,204) on white (Chrome default focus ring) at all widths.
- Contrast: typed text rgb(30,41,59) on white is fine. Placeholder colour rgb(156,163,175) on white is about 2.6:1, below 4.5:1. Unchanged by this commit.

## Findings
1. (non-blocking, pre-existing, owner-known) Search box is 30 px high at exactly 768 px; target is 44 px at <=768 px. The `max-md:` variant starts below 768.
2. (non-blocking follow-up, new task suggested) Placeholder colour is gray-400, about 2.6:1 on white, fails the 4.5:1 contrast rule. The placeholder is now the only hint for the "/" shortcut, so it matters more. Suggest slate-500/600 via a `placeholder:` utility, like `raise-tag-button-contrast`. Task text says "placeholder colour unchanged", so out of scope here.
3. (info) At xl the 128 px box leaves only about 40 px spare. A longer future translation (over about 100 px) would clip again. The test guards en and pl only.
