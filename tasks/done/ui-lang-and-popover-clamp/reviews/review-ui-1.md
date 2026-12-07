# UI review 1: ui-lang-and-popover-clamp (commits 7aafdd3, 82cb655)

Verdict: APPROVED

Environment: throwaway hub on an ephemeral port, Chrome via Playwright, widths 1440/1280/768/375. Screenshots: `screenshots-ui1/` (index-{en,pl}-W.png; popover-sSENS-nNOTE-LANG-W.png, "under" state; s1 = sensitive on, n1 = pinned note).

## Tests
- `tests/ui/test_0054_open_thread_follows_index_language.py`: 2 passed.
- `tests/ui/test_0051_tag_editor_popover_phone_position.py`: 5 passed.

## 1. Language switch with a thread open (storage-event path)
At 1440, 1280, 768 and 375 px: thread with a shortened slug open in `#doc-frame`; switched en to pl on the index page, then back to en.
- Iframe switcher label: "Language" to "Jezyk" (pl pressed = true) and back, no reload (page marker kept), at all 4 widths.
- Slug notice: English text to Polish text and back at all 4 widths.
- No horizontal overflow at any width. At 375 px the left pane is collapsed after a thread opens; the user must expand it (toggle, 44 px wide) to reach the switcher. The notice is already in the new language when the pane is shown again.

## 2. Tag popover below sticky bars
Scenarios: +tag button centred, and scrolled under the thread bar. 375 and 768 px; with and without pinned note (bar bottom 56 px, note bottom 96 px); sensitive on and off; en and pl (16 combinations).
- 375 px: popover top is 60 px (no note) and 100 px (note), both at or below the bars (56/96) in all 8 combinations. Fully inside the viewport. It does not cover the +tag button or the controls (the button is under the bar in the "under" state). Polish labels fit, no clipping.
- 768 px, button centred: popover sits beside the button and below the bars, as before.
- 768 px, button scrolled under the bar: popover top is -36 px, so it is under the bar and partly above the viewport (finding 1). Same in all 8 combinations; unchanged by this batch.

## Findings
1. Low, non-blocking (pre-existing, outside the task, which names the phone only): at 768 px the absolute popover follows its +tag button under the sticky bars (top -36 px). The button is hidden too, so behaviour is consistent, but the open form is partly unreachable until the user scrolls back. Option: clamp in the tablet layout too, or close the popover when its button leaves the visible area. The author already raised this as an open question.
2. Nit: at 375 px the language switcher is reachable only after expanding the collapsed left pane, so the iframe change is not visible while the switch is made. By design, no action.

No violations of contrast, touch-target, overflow or focus rules were observed in the changed areas.
