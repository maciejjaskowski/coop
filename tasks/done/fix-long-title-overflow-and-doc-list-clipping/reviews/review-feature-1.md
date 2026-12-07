# Feature review 1: fix-long-title-overflow-and-doc-list-clipping (be14173)

No agents/REVIEW_FEATURE.md exists; I judged the acceptance criteria in the task file.

| Criterion | Result |
|---|---|
| h1 wraps unbroken titles, page not wider than viewport at 375 | Met. `min-w-0 break-words`; scrollWidth 375 at 375 px for 120-char, spaced, URL-like and Polish titles. |
| Doc list truncates title and slug with ellipsis, full text in `title` attr | Met. `[data-thread-title]` and `[data-thread-slug]` truncate; verified in Chrome. |
| No sideways scroll at 375 for any title length | Met on `/` and on the doc page (5 title shapes). |
| 1280/1440: ~120-char title does not push language switcher/search off screen | Met. At 1440: switcher right edge 1284, search 1424 (viewport 1440). Test also covers 1280. |
| `/` no sideways scroll at 375 with short titles | Met (scrollWidth 375). |

Evidence: backend 370 passed; scripts 111; scripts/bridges 91; new UI file 8 passed in 5 consecutive runs; 7 related UI files pass (search-box file: 3 skipped, SEARCH_BOX_SHOTS_DIR not set, expected).
Mutation checks (git archive copies): removing the h1 classes fails 3 doc-page tests; removing `max-w-[calc(100%-1rem)]` fails 2; removing right-pane `min-w-0 overflow-hidden` fails 2; removing `truncate` fails the ellipsis test.
Flaky doc-page test at 1280: not reproduced (5 full runs, all green).

Findings (non-blocking):
1. At 375 px on `/` the right pane is 0 px wide, so "Select a thread" is clipped and clicking a card opens a thread nobody sees until the user collapses the left pane. Documented limit; sibling task fix-landing-page-horizontal-scroll-at-375 owns the phone layout. Merge conflict risk: this commit edits the `#left-pane` and `#right-pane` class lists (index.html, around lines 11 and 36) and `docCardHtml`; the sibling very likely edits the same lines. Keep the sibling layout on conflict and re-run test_0051_long_title_containment.py.
2. Possible flake source (not reproduced): the tests measure layout right after `wait_for_selector("header h1")`. Waiting for `#language-switcher` to be visible first would remove a timing race.

VERDICT: APPROVED
