# UI review, round 1: put-listener-stop-control-in-sticky-thread-bar

Commit 6b74e0b. Verdict: **APPROVED**

Method: real Chrome (Playwright), throwaway hub on a free port, seeded thread with 8 sections, 2 listeners, sensitive mode on, scrolled 1500 px. Widths 1440, 1280, 768, 375; en and pl. Screenshots: `screenshots-ui1/` (`{en,pl}-{w}-scrolled.png`, `en-{w}-focus.png`, `en-1280-hover.png`, `en-1280-disabled.png`).

## Measured

| Check | Result |
|---|---|
| Visible only when an agent listens | Pass (hidden with none, shown with 1 or 2) |
| Count shown | Pass ("■ 2", "■ 1") |
| aria-label | Pass: 1 listener "Stop agent solo"; 2 listeners "Stop all 2 agents"; pl "Zatrzymaj wszystkich agentów (2)"; title equals label |
| Click stops all; disabled during call | Pass (disabled: true during a 1.2 s delayed call) |
| Focus after last stop | Pass: search box, after mouse click and after Space/Enter |
| Target size | 1440/1280: 41x24 (>=24 ok). 768/375: 44x44 (ok) |
| Contrast | glyph/count slate-700 on white 10.35:1; hover rose-700 6.29:1; focus ring indigo-600 on white 6.29:1 (>=3:1); disabled is exempt |
| Focus visible | solid 2px rgb(79,70,229), offset 2px, not clipped by the bar |
| Keyboard | Tab reaches it, Enter and Space both stop |
| Overflow | none at all four widths, both languages |
| Bar height | 56 px at all widths (<=56) |
| Overlap | no overlap of the control with breadcrumb, select, purpose or sensitive-note chip; hit-test at control centre at 375 returns the button itself; sensitive note not truncated |
| Truncation at 375 | Title "A rather lon…", section "Sec…", select 116 px wide: acceptable, no overlap. At 768 only the title truncates |

Tests: test_0011_0056_stop_listener_in_sticky_thread_bar 12 passed; test_0011_0056_stop_agent_from_the_thread 21 passed; test_0052_sensitive_note_in_thread_bar 13 passed.

## Findings

1. **Low (optional, non-blocking): the control is a bare "■ 2" with no border or visible word.** A new user can read it as a status count, not a button. The label exists only in the tooltip and for screen readers. Consider a faint border or a visible "Stop" word at >=1280 px. The 2 px ring and hover colour help, so no change is required for approval.
2. **Info: stop-all has no per-agent choice and no confirmation.** The task states this as an open question; per-agent stop stays in the header list. One click ends every Listener (recoverable by a new listen). No change requested.
3. **Info: focus return after a mouse click depends on the button having focus.** In Safari, buttons do not take focus on click, so focus does not move to the search box there. Chrome verified. Keyboard use is unaffected.
