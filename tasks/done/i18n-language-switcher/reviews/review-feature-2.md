# Feature review, round 2: i18n-language-switcher (rework b392506 on 9b07682)

## Checks
1. Surviving mutation killed (git-archive copies): MET.
   - Drop `render(lastState)` in `setUiLanguage()`: `test_switching_redraws_the_time_of_a_comment_already_on_the_page` fails (1 failed, 13 passed).
   - Drop `uiLanguage()` from `datumKey()`: same test fails (1 failed, 13 passed).
2. Move from sticky thread bar to page header row: NOT a deviation. The task criteria say only "visible in the UI (`pl` and `en`)". ADR 0054 says only "The UI has a language switcher". Neither names the sticky bar. (My round 1 text "in the sticky thread bar" was my own reading, not the task text.) The move also fixes the round 1 UI finding (long title shrank to "A f...").
3. Acceptance criteria: all MET. Visible switcher; no reload; `localStorage["interactive-doc-lang"]` written and survives reload; touch target, keyboard test, ui-inventory entry. Storage failure still switches (test passes).

## Test runs (sandbox off)
- `test_0054_language_switcher.py`: 14 passed (two clean reruns). One run had `touch_targets[desktop]` fail once; it passed 3/3 alone and 2/2 full reruns = flake.
- Backend: 359 passed, 1 skipped.
- `test_tab_walk_controls_not_covered_by_sticky_bars` 6 passed; `test_contents_panel_layout` 6; `test_wide_screen_utilization` 19; `test_0049_agent_liveness` 3; `test_0017_offline_outbox` 2; `test_favicon` 3: all pass.
- `test_sticky_thread_header_and_toc_scroll_spy.py`: 41 passed, **1 failed**, repeatable.

## Findings
1. (high) Regression: `test_sticky_thread_header_and_toc_scroll_spy.py::test_empty_default_sections_start_collapsed_and_first_real_section_is_near_top` fails with `421.25 < 400` at XL width (1280x720). It passes on ad561c1 (upgrade) and on 9b07682, so the rework causes it. The switcher is a new item in the wrapping header row (`_template/doc.html` ~line 745) and adds about 21 px of height, so the first real section sits lower. Fix: keep the header row on one line at XL (for example put the switcher on the same line as the status, or shrink the search box), or move it to a place that adds no height. Do not raise the 400 px limit. Then run the sticky-header file again.

Verdict: CHANGES REQUESTED
