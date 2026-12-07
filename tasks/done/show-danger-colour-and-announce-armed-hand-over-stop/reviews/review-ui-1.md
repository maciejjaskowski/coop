# UI review, round 1: show-danger-colour-and-announce-armed-hand-over-stop (commit 2bb6992)

Verdict: CHANGES REQUESTED (two small keyboard/consistency findings; the acceptance criteria themselves are met)

Method: real Chrome (channel chrome; bundled chromium missing), throwaway hub on a free port, en and pl, widths 1440/1280/768/375, one pending hand-over for agent-old. Official test file: 7 passed. Screenshots: `screenshots-ui1/` (normal-*, armed-*, armed-langswitch-*, armed-keyboard-focus-en-1280.png).

## What passes
- Danger colour: text and border rgb(185,28,28), weight 600, also on hover. Contrast 6.47:1 against real background (computed from first opaque ancestor = white). The page has no dark or alternate colour scheme, so nothing else to check.
- Touch target: armed button 44 px high at 768 and 375 (26 px at >=1280, above the 24 px desktop minimum). All hand-over buttons >=44 px at <=768.
- No horizontal overflow in any of 8 combinations (pl at 375: button 343 px wide, wraps to 2 lines, fits).
- Live region `#hand-over-armed-status`: role=status, class sr-only, accessibility tree shows `status: "Stop agent-old now? Click again to confirm"` (pl: "Zatrzymać agent-old teraz? Kliknij ponownie, aby potwierdzić"). Empty when unarmed and after disarm.
- Focus stays on the armed button after the first click (all combinations); with the keyboard (Tab, Enter) a 2 px indigo focus ring shows around the red button (see keyboard screenshot).
- Disarm after timeout: 5.0 s, style and status text cleared.
- Language switch while armed (en to pl and pl to en, 1440 and 375): stays armed, label and live region text switch language and are re-announced. Focus moves to the language button the user clicked (expected).
- Neighbours: "Start fresh agent" is identical before and after (position, size, colour, weight). Only the armed button grows wider (e.g. 182 to 272 px at 1280), nothing else moves except at 375 where it was already on its own row.

## Findings
1. (low) Clicking elsewhere does not disarm. Clicking an empty area of the page, at 1440 and 375 in en and pl, leaves `data-armed="true"` and the status text in place until the 5 s timer ends. Tab away and Escape also do not disarm. Risk: a user who moves on can confirm the stop by accident within 5 s. Not an acceptance criterion; the request listed this check, so report it. Suggest disarm on blur/outside click/Escape, or record it as a follow-up.
2. (low) Keyboard focus is lost when the timeout disarms. After the 5 s timer the button is rebuilt and `document.activeElement` is BODY. A keyboard or screen reader user who armed the button and waited has to Tab from the page start again. Suggest re-focusing the rebuilt button (as the arm step already does) when it had focus.
3. (nit) Focus ring (indigo, #4f46e5) on a red border: still visible (screenshot), no change needed unless the team wants a red ring.

Limitations: no real screen reader used; the accessibility-tree check uses Playwright aria snapshot. No dark mode exists in the template, so none was checked.
