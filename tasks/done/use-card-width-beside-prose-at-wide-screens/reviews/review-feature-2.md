# Feature review 2: use-card-width-beside-prose-at-wide-screens (78d8d77)
Verdict: APPROVED

Round 1 findings
1. Multi-column board (card vs viewport): FIXED. Container query on `.section-card` (min-width 1200px); test_narrow_card_of_a_two_column_board_stays_one_column passes. Mutation (threshold 1200 -> 100): 4 tests fail.
2. Short prose split: FIXED. Class `section-prose-long` only at >= LONG_PROSE_MIN_TEXT_CHARS (1500); short test passes. Mutation (threshold 0): 1 fails.
3. Reading order: accepted limit, documented.
4. break-inside: FIXED in CSS (p, ul, ol, blockquote, pre, li). NON-BLOCKING: no test covers it; deleting both rules leaves 14/14 green.
5. Spanning children: accepted.
6. Round 1 UI blocking: unbroken-string overlap FIXED (overflow-wrap: anywhere; test clipped==0 at 3 widths; mutation removing it: 3 fail). 2560 gutter FIXED (column pair capped at 2*100ch+gap; gap test <= 64px passes at 1536/1920/2560).

Regression check
- `git diff 57cfef9 78d8d77 -- _template/doc.html`: only the v89 entry, the CSS block (media query replaced by container query), LONG_PROSE_MIN_TEXT_CHARS + isLongProse, `section-card` class, and the prose class. No deleted sticky-thread-bar CSS; restore is complete.
- Criteria: 1 MET for long cards (two columns at >=1200px card), short cards one column by design; 2 MET (<=100ch each column); 3 MET (sticky test 42 passed).

Test runs (one file at a time, sandbox off)
- test_use_card_width_beside_prose: 14 passed
- test_sticky_thread_header_and_toc_scroll_spy: 42 passed
- test_collapse_controls_and_persisted_state: 35 passed
- test_wide_screen_utilization: 19 passed
- test_contents_panel_layout: 6 passed
- test_0051_long_tag_containment: 6 passed
- backend: 403 passed
No flakes. Mutations ran on a git archive copy under $TMPDIR only.

Non-blocking: template v89 vs upgrade v97 (merge agent renumbers); the task file says "12" tests, actual is 14.
