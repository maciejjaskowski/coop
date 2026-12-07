# UI review 1: raise-send-button-touch-target (commit 894d871)

Verdict: **APPROVED**

Method: repo UI fixtures (tests/ui/conftest.py hub + Chromium), throwaway test in $TMPDIR, viewport height 800, doc with sections General and Pricing. Measured with getBoundingClientRect. Raw data: screenshots/m375.json, m767.json, m768.json, m1440.json.

## Send button (Touch target principle)

| Width | Send w x h | Textarea h | Aligned | Page overflow | Result |
|---|---|---|---|---|---|
| 375 | 66.5 x 44 | 44 | yes | none | pass |
| 767 | 66.5 x 44 | 44 | yes | none | pass |
| 768 | 66.5 x 38 | 38 | yes | none | pass, unchanged |
| 1440 | 66.5 x 38 | 38 | yes | none | pass, unchanged |

Boundary is exact: 767 gets 44 px, 768 keeps 38 px (Tailwind max-md = max-width 767 px). The textarea stretches with the button (flex row), so both are 44 px high on phone; no misalignment.

Screenshots: screenshots/send-375.png (full page), send-767.png, send-768.png, send-1440.png.

## Viewport and thumb reach
- Send right edge is 298 px at 375 px: row fully inside the viewport, no horizontal scroll.
- Textarea is only 146.5 px wide at 375 px (side "+" rails take about 77 px each side, plus card padding). Pre-existing finding (not a blocker): reclaim rail width on phone (View Utilization principle).
- Send sits at x 232-298, about 77 px from the right edge: reachable by the right thumb, clear of the system gesture edge.

## Other touch targets at 375 px (findings, not part of this task)
Under 44 px (w x h):
- `+tag`: about 28 x 16 (known)
- `edit` pencil next to action chips: 27.5 x 16.3
- `+` add-section rail: 24 wide
- `M` marker 19.2 x 18.3; `x` marker small
- Drag handle 10.9 x 24
- Action chips: Looks good 83.8 x 24, Needs changes 106.7 x 24, Done x 24
- `+ new action` text link: small height
- Collapse all / Expand all / Hide outdated: 26 high
- Section summary rows 221 x 28
- Search input 320 x 30; thread select 137 x 29
- Auto-open checkbox 16 x 16
- Attach (paperclip) control under the Send row: small; gap to Send about 8 px, so a Send tap cannot hit it.
- Direct neighbours of Send: the textarea (8 px gap) and the attach control. No mis-tap risk found.

## Not verified
- Multi-line textarea growth beside the 44 px Send (my extra run did not finish); test_auto_growing_comment_box covers growth separately.
- Real touch device: only emulated widths, no touch emulation.

Throwaway test lived in $TMPDIR (not committed). Hubs 8161/8123 and pi bridge not touched.
