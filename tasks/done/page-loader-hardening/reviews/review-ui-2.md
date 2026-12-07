# UI review 2: show-error-when-a-shared-script-fails-to-load (rework commits ccfa98c, 3ec0811)

Verdict: APPROVED (no open findings; one INFO note)

Method: Playwright (Chromium) against throwaway hubs on free ports. Pages: index, archive, doc. Languages: en, pl. Widths: 1440/1280/768/375 (height 800). Aborted scripts: page-messages.js and escape-html.js (index, archive); purify.min.js and escape-html.js (doc). 48 combinations. Screenshots and `results.json`: `screenshots-ui2/`. Test file `tests/ui/test_0054_show_error_when_a_shared_script_fails_to_load.py`: 36 passed.

## Round-1 findings
- U1 (MEDIUM) FIXED. In all 48 cases the banner has computed `position: static`, sits at top 0 (height 69 px; 85 px at 375), and no other element overlaps it. Header, links and title start below it (h1 top 109/125 px on index and archive, 138/153 px on doc). No content is covered.
- U2 (LOW) ACCEPTED. With page-messages.js blocked the labels are still empty, but the banner is visible and Reload works (see `index-en-375-page-messages.js.png`).
- U3 (LOW) FIXED. Focus ring on Reload: box-shadow 2 px rose-50 gap + 2 px rose-900 ring (visible in screenshots; the test checks >= 3:1).

## Checks (all pass)
- No horizontal overflow (scrollWidth == clientWidth) in all 48 cases.
- Index: both panes start under the banner and end at 800 px (viewport bottom). With a 3000 px child added, `#left-pane` scrolls (scrollTop 300 reached) and the document itself does not scroll (scrollHeight 800), at 1440 and 375.
- Reload button 44 px high; width 78 px (en) / 90 px (pl).
- First Tab lands on Reload in all 48 cases.
- Banner has `role=alert`; text is translated en/pl.
- Contrast >= 4.5:1 (UI test: text and button).
- Reload recovers: after un-blocking the script and clicking Reload, the banner is gone (index 1440 and 375, archive and doc 1440; doc heading shows).
- Healthy pages: no banner in 24 of 24 healthy runs. Index and archive screenshots at 1440 and 375 (en and pl) are byte-identical to the `upgrade` worktree; pane rectangles and overflow are identical. Doc differs only because of per-run data (slug, time). Copies of the upgrade index screenshots: `screenshots-ui2/healthy-upgrade-index/`.

## Findings
None.

INFO: the in-flow banner takes 69 px (85 px at 375) of vertical space until the user reloads. This is the intended trade-off. The template tag v115 is a claim and not flagged.
