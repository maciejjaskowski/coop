# UI review 1 (agents/REVIEW_UI.md): fix-lost-toggle-on-poll-rerender

Method: throwaway pytest with the repo `tests/ui` conftest hub fixture, real Chromium, real mouse click on the section summary racing a poll `render()` (`setTimeout(0)` after the click). Widths 375, 768, 1440. Both directions. Screenshots: `screenshots/ui1-<width>-<open|closed>-d0-{1-before,2-after,3-reload}.png`.

| Width | open -> collapsed | collapsed -> open | after reload | console errors |
|---|---|---|---|---|
| 375 | kept | kept | kept | none |
| 768 | kept | kept | kept | none |
| 1440 | kept | kept | kept | none |

- No lost content principle: the click is no longer lost by a poll re-render. Fixed code 12/12 pass; the same test on the mutant (calls removed) fails 6/6 at delay 0.
- Flicker / layout shift: the section top moves 12 px when its state flips (e.g. y 638 -> 626 at 375). This is the normal details margin change; scrollY stays 0 and other sections keep their state. The re-render adds no shift. No flicker seen in the before/after shots.
- No surprises: after collapsing, the section can show the red updated dot because the re-render brought new content (`ui1-375-open-d0-2-after.png`). Expected.
- Touch targets / other principles: no UI element added or changed.
- Console: no errors or page errors in any run.

Verdict: APPROVED
