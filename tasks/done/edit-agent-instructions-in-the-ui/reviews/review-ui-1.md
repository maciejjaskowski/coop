# UI review 1: edit-agent-instructions-in-the-ui

Commit e853970, agents/REVIEW_UI.md. Real Chrome (Playwright, channel chrome) on a throwaway hub on an ephemeral port with a temp data dir (not 8123 or 8161). Screenshots in `screenshots-ui/` (full-page; the sticky header shows twice in tall shots, a capture artifact). Verdict: **APPROVED**.

Checked doc: two variants. Variant B has name, text and the on_stop hook set to `<img src=x onerror=window.__pwned=1><script>window.__pwned=2</script>`.

| Check | 1440 | 1280 | 768 | 375 |
|---|---|---|---|---|
| Horizontal overflow | 0 | 0 | 0 | 0 |
| Controls under 44 px | 24 px desktop size (by design above 768) | same | none | none |
| Hostile markup run (`__pwned` unset) | pass | pass | pass | pass |
| `<img>` created in panel or diff | 0 | 0 | 0 | 0 |
| maxlength on fields | 100, 20000, 5000 x3 | same | same | same |
| Focus outline on Save | 2 px solid indigo | same | same | same |

- en and pl: both rendered from the catalog (Instrukcje dla agenta, Nowy wariant, Haki, Zapisz). Same results at all widths. Screenshots: `instructions-en-{1440,1280,768,375}.png`, `instructions-pl-{1440,1280,768,375}.png`.
- Hostile markup is shown as literal text in the name field, text area, variant button, compare selects and the diff box.
- `maxlength` is on name (100), text (20000) and the three hook fields (5000), as in `limits` from GET.
- At 20 variants (the limit) "New variant" is disabled: `instructions-at-variant-limit-1280.png`.
- A PUT with text over the limit answers 400 (checked through the API in the same run).
- Contrast 4.5 and touch targets: covered by the passing `test_0056_controls_show_a_focus_outline_and_have_contrast` and the touch tests in the 23-test UI file. My own run measured sizes, overflow, focus style and markup only; it did not compute contrast.
- I viewed en-375 and pl-1280. The layout is clean, no clipping.

## Must
None.

## Should
None.

## Nit
1. The disabled "New variant" shows no reason at the limit. A short note or `title` with the limit would help the owner. Needs a catalog key in en and pl; optional.
2. At 1440 and 1280 the desktop controls are 24 px high, as the inventory states; no change needed.
