# UI review 1: resolve-section-action (commit f460cbb)

Verdict: CHANGES REQUESTED

Method: repo UI fixtures (`hub`, bundled Chromium via playwright), throwaway test in $TMPDIR, viewports 1440x900 and 375x800. Screenshots in `screenshots/ui1-*.png` (I looked at them).

## Findings

### F1 (medium, No surprises / keyboard use): focus is lost after Resolve or Unresolve
After the button gets focus and the user presses Enter, the section re-renders and `document.activeElement` becomes `BODY`. A second keypress (Space, to Unresolve) does nothing. Keyboard users must tab through the whole page again after each use. Seen at 1440 and 375. Fix: after re-render, restore focus to the new `button.resolve-toggle` of the same `data-section-id`.

### F2 (low, discoverability): no tooltip or accessible name
The button has no `title` and no `aria-label`. The task asks for a tooltip with the term "Resolved section". Add `title` to the button (both variants) and to the chip.

### F3 (low, keyboard): no visible focus ring seen
After `.focus()` on the Beta button (`ui1-1440-3-focus.png`) no ring is visible (computed outline-style none). Programmatic focus may hide the ring; check with a real Tab press and add a `focus-visible` style if missing.

### F4 (info, Touch target): desktop height is exactly 24 px
Desktop button: 62 x 24 px (passes). 375 px: 62 x 44 px (passes). At 375 the 44 px button wraps below the title and makes each collapsed row about 100 px high (`ui1-375-4-hidden.png`). Accepted trade-off, but it costs View Utilization.

## Passed
- Resolve: chip "Resolved" and "Unresolve" appear, section stays open (`ui1-1440-2-resolved.png`).
- Hide outdated collapses exactly the Resolved sections; chip and button stay visible on the collapsed row; open states [false, false, true] (`ui1-*-4-hidden.png`).
- Unresolve on a collapsed row does not toggle the details (stays collapsed, chip gone).
- Agent reply to a collapsed Resolved section: chip gone, button back to "Resolve", row stays collapsed, red updated dot (8x8 px) next to the title and in the contents panel (`ui1-1440-6-after-reply.png`). It takes about 0.9 s (agent event poll, not a user action).
- General, Artifacts and Notatka wspolna: no Resolve button (`ui1-*-7-general-artifacts.png`).
- Reload: chip and collapsed state persist (`ui1-*-8-reload.png`).
- No lost content: an unsent draft in the section textarea stays after Resolve.
- No horizontal scroll at 375.

## Performance (0.2 s feedback, 0.5 s done)
Local hub, so network is not included. Resolve click to chip: 24 ms at 1440, 90 ms at 375. Hide outdated to collapsed: 26 ms and 20 ms. Pass locally. The chip waits for the PUT response (not optimistic), so it adds one round trip for EU users; fine under 0.5 s, note only.

## Required for APPROVED
F1 (focus restore), F2 (tooltip). F3 to confirm or fix.
