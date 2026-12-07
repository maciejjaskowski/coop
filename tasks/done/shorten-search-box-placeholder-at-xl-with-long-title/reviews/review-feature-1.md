# Feature review 1: shorten-search-box-placeholder-at-xl-with-long-title (c854052)

Verdict: APPROVED

Checks
- AC1 holds: en "Search (/)" and pl "Szukaj (/)" are catalog strings. test_0054_search_box_placeholder_fit.py: 5 passed, 4 screenshot tests skipped (no env var), at 1280 and 1440 px, en and pl.
- Mutation (git archive copy): en placeholder reverted to the long text makes both 1280 and 1440 en tests fail.
- test_0054_message_catalog (10) and test_0054_language_switcher (14) pass.
- renderSearchBox() runs at load and in setUiLanguage().

Findings (non-blocking)
1. AC2 (title wraps, box keeps width) has no assertion in this test; covered by the earlier long-title task and screenshots.
2. The pl aria-label is not tested; low risk.
