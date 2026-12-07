# UI review 1: fix-landing-page-horizontal-scroll-at-375 (commit 61b6931)

Method: real Chrome (Playwright, channel chrome), throwaway hub on a free port, temp data dir, 5 docs (2 groups, long title, 80-char unbreakable title). Screenshots: `screenshots-ui/` (landing-* and opened-* at 375/768/1280/1440). Script: scratchpad `ui/r.py`.

## Measurements

| Width | scrollWidth/clientWidth | left pane | toggle | right pane / iframe after opening a doc | header height |
|---|---|---|---|---|---|
| 375 | 375/375 | 359 | 16 | **0 / 0** | 86 (wraps in 3 rows, clean) |
| 768 | 768/768 | 384 | 16 | 368 / 368 | 56 |
| 1280 | 1280/1280 | 384 | 16 | 880 / 880 | 56 |
| 1440 | 1440/1440 | 384 | 16 | 1040 / 1040 | 56 |

- No page-level horizontal scroll at any width (goal of the task met). Left pane is 384 px at >= 768, does not squeeze the right pane there.
- Touch targets at 375 and 768: every link/button in the left pane is shorter than 44 px (Archive 42x16, "+ Add thread" 73x16, "Add group", "Get protocol" 16 px high, thread link 18 px high, archive link 16 px high; the collapse toggle is 16 px wide). Inputs and "New thread" button are about 36-38 px high. FAIL. (768 exactly is owner-pending, non-blocking; 375 is not.)
- Contrast: 12 text items under 4.5:1 (slate-400 on white/slate-50 = 2.45 to 2.56: "New agent? Get protocol", "+ Add group", "+ Add thread", slug text, Archive; amber "Sensitive information" badge 3.07). FAIL (pre-existing, same at all widths).
- Focus: first Tab gives the default 1 px auto outline on "+ Add thread"; visible but thin and not styled. Marginal PASS.
- Header wraps cleanly at 375 (title, badge, links on separate rows); no overlap.

## Findings

1. **Doc cannot be opened at 375 (blocking).** At 375 the left pane takes 359 px and the right pane is 0 px wide. Clicking a thread sets the iframe visible but it is 0 px wide, so the user sees no change. The fix removed the scroll by making the list shrink, but the right pane/iframe is unusable. Needs a phone layout (for example hide the list when a doc is open, or stack panes, or auto-collapse the left pane on selection and make the toggle reachable). See `screenshots-ui/opened-375.png`.
2. **Long unbreakable title overflows its card.** The 80-char token title draws past the card edge and under the "Archive" button at 375 and 768 (left pane scrollWidth 782 vs clientWidth 358/383, so the pane scrolls sideways internally). Page scroll is hidden, but content is clipped. Add `break-words`/`min-w-0` to the title. See `screenshots-ui/landing-768.png`. (Hidden by the page test, which seeds no long titles.)
3. **Touch targets below 44 px at <= 768** (list above). Includes the 16 px wide collapse toggle, which is the only way to reclaim width on a phone.
4. **Contrast below 4.5:1** for secondary text and the sensitive badge (pre-existing; non-blocking if the owner defers it, but it was in the checklist).
5. Test gap: `test_landing_page_phone_width.py` checks only scrollWidth at 375 and pane width at 768/1440; it does not seed long titles or open a doc, so findings 1 and 2 pass unnoticed.

CHANGES REQUESTED
