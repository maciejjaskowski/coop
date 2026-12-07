# UI review 2: stop-agent-from-the-thread (commit b22aeee)

Verdict: CHANGES REQUESTED

Method: real Chrome 158 (Playwright channel chrome) for focus tests; throwaway hub, temp data dir, free port. en and pl, widths 1440/768/375, states zero, one, many (4 long + 3 short), huge (20 long ids), silent. Screenshots: `screenshots-ui2/` (viewed: en-375-huge, en-1440-huge, pl-1440-silent, focus-ring). Scripts: `/tmp/claude/rev2/run.py`, `focus.py`, `focus2.py`.

## Round 1 findings re-checked
- #1 focus across polls: FIXED for polls. Focus on stop button of agent-two, after 7 s (2+ polls) and after a new listener joined: same DOM node still focused. Order stable (keyed). BUT see finding 1 (focus after a stop).
- #2 header height: FIXED. `#doc-listeners` is 32 px (1440) / 52 px (768, 375) for zero and one alike. Whole header stays 75 px across one/none/one and during stop (was 67 -> 59 px).
- #3 many/long ids: FIXED (capped). Max 56 px at 1440, 96 px at <=768 for many and huge (20 ids), inner scroll; no horizontal overflow in 30 combinations (scrollWidth == innerWidth). At 375 the first screen now shows content (en-375-huge.png).
- #5 pl silent: FIXED. "agent-one - cisza od 8 min" (pl-1440-silent.png).
- #6 focus ring gap: FIXED. Gap mark-to-button 8 px, 2 px indigo ring offset 2 px, no overlap (focus-ring.png).
- #7 title tooltip: FIXED ("Stop agent agent-one").
- #4 not in sticky bar: unchanged, accepted as optional.

## Still passing
Touch targets 24x24 at 1440, 44x44 at 768/375. aria-label includes id. Tab reaches the button (13th stop), outline solid 2px. Pending state disabled, opacity 0.5. Home page no longer shows the stopped agent. Reload keeps it stopped. A 500 from `/api/listeners/clear` keeps the entry and re-enables the button. Console clean except the Tailwind CDN warning (pre-existing).

## Findings
1. MUST - Focus is lost to BODY after stopping an agent while others remain (race). `stopListener` disables the focused button (`stoppingAgents` + `renderListeners`) before the fetch. Chrome then blurs the disabled button, so `moveFocusAwayFrom` sees `activeElement === body` and does nothing. Measured in real Chrome: stop agent-one with agent-two present, 5 runs: 2 ended on BODY, 3 on agent-two's button (depends on whether a frame runs between disable and response). A keyboard user is thrown to the top of the page: the failure round 1 #1 asked to remove. Same on a failed stop (500): focus ends on BODY although the entry stays. Fix: record `const hadFocus = document.activeElement === button` before disabling and move focus by that flag; or use `aria-disabled="true"` (ignore clicks) instead of `disabled` so focus stays; on failure return focus to the same button. Add a looped UI test (racy): focus stop button, press Space, assert `document.activeElement` is another stop button or the search box.
2. NIT - Capped list (20 ids) shows about 2 entries at <=768 with inner scroll and no hint that more exist; a count or fade would help.
3. NIT - Nothing announces the stop result to screen readers (round 1 suggestion). Optional `role="status"`.

## Required before approval
Finding 1 fixed with a looped focus test. Others optional.
