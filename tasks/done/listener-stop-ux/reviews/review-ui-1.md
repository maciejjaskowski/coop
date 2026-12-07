# UI review 1 - listener-stop-ux

Verdict: CHANGES REQUESTED (one medium finding; the rest are low).

Scope: commits a3c0778, 5bd1068, 338f2ec, 8002d92 on `task/listener-stop-ux`. Real Chromium, throwaway hub on a free port, sensitive mode on (default). Pages with 1, 2, 3, 20 listeners; widths 1440/1280/768/375; en and pl. Raw data: `screenshots-ui1/matrix.json`, `failed.json`, `stale.json`, `hint.json`. Template tags v117-v119 not flagged.

Test run: `tests/ui/test_0011_0056_stop_agent_from_the_thread.py` - 34 passed.

## Findings

1. MEDIUM - The hint line shows when every agent is already visible (false positive). `updateListenersMoreHint()` uses `scrollHeight - clientHeight > 1`. At <=768 px the list is capped at two rows and carries 4 px of padding, so two full rows give scrollHeight 100 vs clientHeight 96. Measured: at 375 px with 3 and 4 listeners, and at 768 px with 6 and 8 listeners, the hint "Agents: 3. Scroll the list to see all." shows although no item is cut off. At 375 px with 5+ listeners it is correct. At 1440/1280 it was correct for 3-8 and 20 listeners. The task says the hint appears only when the list overflows. Fix: test the last `.doc-listener` bottom against the list's client box, or use a tolerance that covers the padding. Screenshots: `screenshots-ui1/hint-false-positive-375-n3.png`, `failed-500-w375-pl.png` (hint "Agentów: 3" with all three agents visible).

2. LOW - The failed-stop message covers page content at 375 px. `#resolve-save-error` is fixed at the bottom, 343x62 px, and overlaps the lower controls ("Hide outdated", "Auto-open", "Agent instructions"). The container has `pointer-events-none`, so the controls stay clickable, but they are hidden for up to 8 s (existing toast pattern, not new). Dismiss is 44x44 at 375 and 24x24 at 1440 (ok). At 1440 it covers only the lower-left margin and the left edge of a comment field. Screenshots: `failed-500-w375-en.png`, `failed-500-w375-pl.png`, `failed-500-w1440-en.png`.

3. LOW - The Polish message wraps inside the agent id at 375 px ("agent-" / "01"). Cosmetic. `failed-500-w375-pl.png`.

4. LOW (nit) - The same text goes to both `#listener-status` and the `role="status"` toast, so a screen reader may announce it twice. Not verified with a screen reader.

5. LOW (nit, pre-existing, out of scope) - With 20 listeners at 375 px the hand-over section lists 20 "Hand over from agent-NN" buttons and pushes the page content far down. Worth a follow-up.

## Checks that passed

- Failed stop (HTTP 500 and network abort; en and pl; 1440 and 375): message "Agent agent-01 was not stopped" / "Nie udało się zatrzymać agenta agent-01" shows; the agent stays in the list; its stop button is enabled again; focus returns to that button with a visible 2 px indigo outline; dismiss works; text contrast 7.6:1. The 8 s auto-hide was not waited out.
- Hint: hidden for 1 and 2 listeners at all widths; shown for 20 at all widths, contrast 7.24:1; translated; not clipped; page horizontal overflow 0 at every width including 375. Count 20 -> 19 after one stop. Correct after resize 1280 -> 375 -> 1440. Hides after stopping down to 3 listeners (desktop).
- Stale response: after a stop the list, sampled for 7 s (about 3 polls), never showed the stopped agent. Forced case (state response held 1.5 s across the stop): agent did not reappear; one `stop_listening` line in the log.
- Stop controls (per-agent x and sticky bar): 44x44 at 768 and 375; 24x24 at 1440/1280 (bar button 39-50 x 24). Names: "Stop agent agent-00" / "Zatrzymaj agenta agent-00"; bar "Stop all N agents". Keyboard: Space on an agent x stopped it and moved focus to the next stop button; Enter on the bar stop stopped all.
- Healthy page (1, 2 listeners): hint hidden, sizes and layout as before, no horizontal overflow.
- Hand-over stop vs stop-agent button (8002d92): no markup change; both carry `data-agent` and name the agent; the difference is documented, accepted.

## Screenshots
`tasks/review/listener-stop-ux/screenshots-ui1/`: `matrix-n*-w*-*.png`, `failed-{500,abort}-w{1440,375}-{en,pl}.png`, `hint-after-stop-375.png`, `hint-false-positive-375-n3.png`.
