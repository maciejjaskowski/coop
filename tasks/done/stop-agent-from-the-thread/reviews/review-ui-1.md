# UI review 1: stop-agent-from-the-thread (commit 93f45f7)

Verdict: CHANGES REQUESTED

Method: real Chromium (Playwright), throwaway hub on a free port with a temp data dir. en and pl, widths 1440/768/375, states zero, one, many (4 long ids of 80 chars plus 3 short), silent. Screenshots: `tasks/review/stop-agent-from-the-thread/screenshots-ui1/` (viewed). Scripts: `/tmp/claude/rev1/run.py`, `/tmp/claude/rev1/focus.py`.

## Passed
- No horizontal overflow in any of 24 combinations (scrollWidth == innerWidth; no listener element past the right edge). Long ids wrap.
- Touch target: button is 44x44 at 768 and 375, 24x24 at 1440 (WCAG 2.2 minimum met).
- Contrast: listener line and silent mark are slate-500 (rgb 100,116,139) on slate-50: 4.55:1 (above 4.5). x button is slate-600.
- Accessible name includes the agent id: "Stop agent agent-one" / "Zatrzymaj agenta agent-one" (also for long ids).
- Keyboard: Tab reaches the button (13th stop), Space and Enter both stop the agent. Focus ring is solid 2px indigo-600, offset 2px; visible (`focus.png`).
- Disabled while pending: with a 1.5 s delayed clear, button is `disabled`, opacity 0.5.
- Stop removes the entry, shows "no agent watches this thread" / "zaden agent nie sledzi tego watku" (pl), survives reload. Zero state and silent state ("agent-one - silent for 8 min") render correctly.
- Home page: after stopping agent-slow on the thread, the home list no longer shows it; the other agent (agent-b) stays.
- Console: no errors and no page errors (only the Tailwind CDN production warning, pre-existing).
- Sticky: `#thread-bar` stays at top 0 (sticky, 56 px) while scrolling; the listener line is in the non-sticky `header` and scrolls away (see finding 4).

## Findings

1. HIGH - Keyboard focus is lost on every poll and on the click itself.
   `render()` calls `renderListeners()` each poll (about every 2.5 s) and `replaceChildren` destroys the focused button. Measured: focus on the stop button of agent-two, after 6 s `document.activeElement` is BODY. Same after a new listener joins, after pressing Space/Enter (button re-rendered for the disabled state, then removed), and after the last stop. A keyboard or screen-reader user cannot reliably reach the button: the focus ring vanishes within seconds and Tab restarts from the top of the page. Fix: update the list incrementally (keep existing nodes keyed by agent_id, toggle `disabled`) or restore focus to the same `data-agent` button after render; after a stop, move focus to a sensible neighbour (next stop button or the search box) and announce the result.
2. MEDIUM - Header height shifts when the list changes.
   `#doc-listeners` height: 16 px (none) -> 24 px (one, 1440; the 24 px button is taller than the text) -> 52 px (many, 1440); at 375: 16 -> 44 -> 92 -> 256 px. The whole page below jumps on a poll that adds or removes a listener (stopping one agent measured 67 -> 59 px header). Fix: reserve a min-height for the line equal to the one-listener height (24 px / 44 px at <=768) so zero and one do not differ, and accept growth only for wrapping.
3. MEDIUM - Many/long ids eat the phone viewport.
   At 375 with 7 listeners the line is 256 px high; the first screen shows only the title, search and the list (`en-375-many.png`), the content is pushed below the fold. Same cause: 44 px target per entry plus one id per row. Consider a collapsed "N agents" summary with expand, or truncating the id with ellipsis and `title`.
4. LOW - The listener list and its stop control are not in the sticky bar.
   Once the user scrolls, the stop button is out of reach (`scrolled-many.png`: header at top -1432). ADR 0056 does not require it, but the stated purpose is a clean slate from inside the thread. Say so in the task notes as accepted, or add a compact indicator to the thread bar.
5. LOW - Silent text is not localized.
   In pl the mark reads "agent-one - silent for 8 min" next to Polish "nasluchuja:" (`pl-1440-silent.png`). `silentText()` has no pl entry. Pre-existing, but this commit puts the mark beside a localized control, so it is now visible. Add a pl catalog key.
6. LOW - Focus ring crowds the agent id at 1440.
   The 24 px button with 2 px offset ring touches the end of the id text ("agent-one" then ring, `focus.png`). The gap between mark and button is `gap-1` (4 px). Use gap-2 or margin so the ring does not overlap text.
7. INFO - x glyph is tiny (about 8 px) inside a 24 px target at 1440 and has no tooltip (`title`) explaining it. The aria-label covers screen readers only. Add `title` with the same text.

## Required before approval
Finding 1 (focus loss) must be fixed, with a UI test that focuses a stop button, waits more than one poll, and asserts the same element is still focused. Findings 2 and 3 should be fixed or explicitly accepted by the owner. Findings 4-7 are optional.
