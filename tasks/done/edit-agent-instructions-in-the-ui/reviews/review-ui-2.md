# UI review 2: edit-agent-instructions-in-the-ui

Commit 77634a2, agents/REVIEW_UI.md. Real Chrome 158 (Playwright, channel chrome) on a throwaway hub on an ephemeral port (57479) with a temp data dir; not 8123 or 8161. Doc with 20 variants (the limit). Screenshots in `screenshots-ui2/`: `limit-hint-{en,pl}-{1440,768,375}.png` (full page) and `...-panel.png` (panel only). I viewed en-1440 and pl-375 panel shots. Verdict: **APPROVED**.

| Check | 1440 | 768 | 375 |
|---|---|---|---|
| Hint text en | "Limit reached: at most 20 variants" | same | same |
| Hint text pl | "Osiągnięto limit: najwyżej 20 wariantów" | same | same |
| Both from catalog (`instructions.limit_reached`) | yes | yes | yes |
| Contrast (slate-700 on white) | 10.35:1 | 10.35:1 | 10.35:1 |
| Horizontal overflow (scrollWidth = viewport) | none | none | none |
| Hint inside panel (right edge <= viewport) | 1415 <= 1440 | 743 <= 768 | 350 <= 375 |
| "New variant" height (unchanged) | 24 px | 44 px | 44 px |
| "New variant" disabled | yes | yes | yes |

- The hint is a 12 px `<p>` between the header row and the variant list; it wraps inside the panel, no clipping in en or pl.
- Touch targets: the same as round 1 (24 px above 768 px by design, 44 px at 768 and below).
- No `role` and no `aria-live` on the hint. It is static text in reading order, so a screen reader reads it with the panel. When the 20th variant is saved the panel re-renders; the existing `#agent-instructions-status` (`role=status`) announces "Saved", and the hint appears in the DOM but is not announced by itself. This is acceptable; see nits.
- UI file `test_0056_agent_instructions_editor.py`: 25 passed (sandbox off), including the hint tests and the contrast/focus/touch tests.

## Must
None.

## Should
None.

## Nit
1. The disabled "New variant" button has no `aria-describedby` to `#instr-limit-hint`. A disabled button is not focusable, so the gain is small; optional.
2. After saving the 20th variant the hint is not announced. Optional: give the hint `role="status"`.
