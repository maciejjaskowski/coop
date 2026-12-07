# UI review 2: fix-landing-page-horizontal-scroll-at-375 (rework commit a040c11)

Method: real Chrome (Playwright, channel chrome, sandbox disabled), throwaway hub on a free port, resolved temp data dir, 5 docs in 2 groups incl. an 80-char unbreakable title, sensitive mode on. Fresh browser context per width (no stored collapse state). Screenshots in `screenshots-ui/` (`r2-landing|opened|focus|listback|switched|reloaddoc-<width>.png`).

## Round-1 blocking finding (a): FIXED

| Width | page scrollW/clientW (all states) | landing: left pane / toggle | after opening a thread: left / right / iframe | toggle click returns list |
|---|---|---|---|---|
| 375 | 375/375 | 331 / 44 x 800 | 0 (collapsed) / 331 / 331 | yes: left 331, toggle shows "◂" |
| 768 | 768/768 | 384 / 16 | 384 / 368 / 368 | collapse and re-open both work |
| 1280 | 1280/1280 | 384 / 16 | 384 / 880 / 880 | same |
| 1440 | 1440/1440 | 384 / 16 | 384 / 1040 / 1040 | same |

- At 375 a thread opens, the list auto-collapses, the iframe is 331 px wide and its content has no sideways overflow (frame scrollW 331 = clientW 331). The toggle is 44 px wide (full height 800), meets the >= 44 px target, and brings the list back. See `r2-opened-375.png`, `r2-listback-375.png`.
- At 375 the iframe is hidden on first landing (list fills the screen); fine.

## (b) >= 768 unchanged: PASS
Left pane 384 px, right pane 368/880/1040 px, toggle still 16 px, doc not auto-collapsed on open. No change versus round 1.

## (c) Other states: PASS
- Switching docs: at 375 re-open list via toggle, pick another thread, list collapses again, URL becomes `?doc=third-normal-doc`, iframe 331 px. At >= 768 the iframe swaps in place.
- Reload / direct load with `?doc=` at 375: list collapsed, doc visible 331 px, toggle brings list back; no page scroll. Same at 768/1280/1440 with list kept open.
- Language switcher (English / Polski) inside the doc is visible and within the 331 px frame at 375; sensitive badge shows in the list header at every width and in the doc header ("Sensitive information") without overflow.
- Focus: the toggle shows the default 1 px blue auto outline (visible, see `r2-focus-375.png`). Thin but visible.

## Notes (out of scope / non-blocking, not verdict-relevant)
- 80-char title still draws past its card and under "Archive" in the list at 375 (`r2-listback-375.png`); follow-up task already decided.
- List links stay under 44 px high; pre-existing contrast; exactly-768 px pending owner.
- The toggle glyph is tiny (about 8 px) inside the 44 px button; the button is easy to hit but the arrow is hard to see. Cosmetic.
- Auto-collapse on open on a phone does not write localStorage; reloading a `?doc=` link collapses again, which is the desired behaviour.

## Findings
None blocking.

APPROVED
