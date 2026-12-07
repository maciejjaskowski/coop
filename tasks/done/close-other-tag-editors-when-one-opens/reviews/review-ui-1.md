# UI review 1: close-other-tag-editors-when-one-opens (commit bd77004)

Verdict: APPROVED

Method: throwaway hub (ephemeral port, temp data dir), real Chrome via Playwright, doc with 7 sections, widths 375/768/1440, languages en and pl. Sequence per run: open editor 0, 1, 2, 1, 0 (mouse clicks), then count visible editors. Screenshots: `screenshots/review-{en,pl}-{375,768,1440}.png` (one editor open) and `-focus.png` (focus on Save). `blocked-*.png` show finding N1.

## Results
| Check | 375 | 768 | 1440 | en/pl |
|---|---|---|---|---|
| Only one editor visible after each open (0,1,2,1,0) | 1,1,1,1,1 | 1,1,1,1,1 | 1,1,1,1,1 | same |
| Horizontal overflow (scrollWidth - clientWidth) | 0 | 0 | 0 | same |
| Popover inside viewport | yes (8..367 of 375) | yes | yes | same |
| Focus visible (+tag, input: 1px auto Chrome ring) | yes | yes | yes | same |
| +tag size | 44x44 | 27x16 | 27x16 | same |
| Save / Cancel / input size | 52(63 pl)x44 / 44x44 / 341x44 | 52x24 / 41x24 / 206x26 | same | pl Cancel 38x24 |
| Contrast +tag (slate-600), Cancel (slate-500) on white | >= 4.5 (7.6 / 4.8) | same | same | same |

## Blocking findings
None.

## Non-blocking findings
- N1 (pre-existing, made visible by this task): at >= 768 px the open popover sits under its +tag and can cover the +tag of the next section when sections are adjacent (the Artifacts +tag under the General popover; see `blocked-en-1440-1.png`). A mouse click on the covered +tag hits the popover form, so the user must click elsewhere first. Escape or an outside click closes it. Not caused by this change; the new close-others logic works once the click reaches the button.
- N2 (known, per brief): at exactly 768 px the +tag, Save, Cancel and input are 27x16 / 24 px high, below 44 px, because `max-md` stops at 767 px. Same as the known non-blocking issue.
- N3: input placeholder text (slate-400) is below 4.5:1. Placeholder only, not a control label; pre-existing.
- N4: at 375 px the fixed popover has no top offset, so it sits at its static position (bottom area of the viewport in the screenshots) and covers section content. It fits the viewport. Pre-existing.

## Look at screenshots
Checked `review-en-768.png`, `review-pl-375-focus.png`, `blocked-en-1440-1.png`: one popover only, text not clipped, pl labels fit.
