# UI review 1: contain-long-tag-in-section-header (commit 2a36c1a)

Method: throwaway pytest (repo `tests/ui/conftest.py` hub fixture, playwright interpreter) at 375, 768, 1440. Cases: 200-char unbroken tag, 40-word tag with spaces, 1 long + 4 short tags, 200 Hebrew letters (RTL), 8 x hostile `<img onerror>` tag, 2 short tags. I viewed all 6 implementer screenshots and my own screenshots (long, mixed, hostile with the editor open, ToC).

## Principles
- View Utilization: OK. The long chip wraps to the card width and uses the card space; no clipped content. Before screenshots show the chip cut at the card edge at all three widths; after screenshots show the full text.
- At first glance: OK. Section title, then chip, then `+tag` on its own line; the title stays readable.
- No surprises / No lost content: OK. Full tag text is visible without a tooltip; the editor input holds the full value; Save and Cancel are visible.
- Touch target: the `+tag` button is 28 x 16 px at every width (below 24 px height on desktop and 44 px on touch). Pre-existing and known; not part of this change. Chips are `span`s, not interactive, so no target applies. One-line chip height is about 20 px.
- Contrast: chip text rgb(51,65,85) on rgb(226,232,240), about 8:1. OK. Coloured chips unchanged.
- Page overflow: document scroll width equals client width at all three widths in all cases. OK.
- RTL-ish and spaces tags: contained, no overflow.
- Hostile tag: shown as text, no injection (ADR 0051).

## Findings
1. (low, follow-up, not blocking) The Contents panel chip for the same tag is still clipped at 1440 px (visible in `after-long-tag-1440.png`, left panel). The task limits scope to the section header; file a follow-up in `tasks/todo/`.
2. (note, pre-existing) At 375 px, when `+tag` sits right of short chips (x = 202 to 254 px), the 224 px editor popover extends past the viewport edge (right edge 426 to 478 px). The baseline behaves the same with 2 short tags. Follow-up candidate.
3. (note) A wrapped chip at 375 px is 4 lines; acceptable and readable.

The change fixes the defect at all tested widths with no regression found.

Verdict: APPROVED
