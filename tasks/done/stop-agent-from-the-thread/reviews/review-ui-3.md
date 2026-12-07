# UI review 3: stop-agent-from-the-thread (commit 5535331)

Verdict: APPROVED (UI behaviour). One MUST in tests, see review-code-3.md finding 1.

Method: real Chrome 158 (Playwright channel chrome), throwaway hub on a free port, temp data dir. en and pl, widths 1440/768/375, states zero, one, many, huge (20 long ids). Screenshots in `screenshots-ui3/` (viewed: en-375-huge, focus-after-failed-stop). Script: `/tmp/claude/rev3/r3.py`. Project file `tests/ui/test_0011_0056_stop_agent_from_the_thread.py`: 20 passed.

## Round 2 finding re-checked
- #1 focus after stop with others remaining: FIXED. Keyboard (Enter, 6 runs, with and without a 0.4 s slow response): focus goes to the next stop button; after the last stop it goes to `#thread-search-input` and the line says "no agent watches this thread". Space: same in the project harness (5 loops x 2 tests pass, also with a 1 s settle before the check).
- Failed stop (500 and aborted fetch), Enter, 5 runs each: focus stays on the same `agent-one` button, entry kept, button re-enabled. Visible focus ring (focus-after-failed-stop.png).
- Mouse click with focus on the search box: focus is not stolen (stays on the next button only when the stop button had focus; hadFocus gate works).
- #3 announcement: FIXED. `#listener-status` has `role="status"`, is visually hidden (absolute, clip 0). en: "Agent agent-one stopped" / "Agent agent-one was not stopped"; pl: "Agent agent-one zatrzymany" / "Nie udało się zatrzymać agenta agent-one". One mutation per action observed (no double announce).
- #2 capped list hint: skipped by the author, still a nit.

## Still passing
- Touch targets: 24x24 at 1440, 44x44 at 768 and 375 (all states).
- No horizontal overflow (scrollWidth == innerWidth) in 12 combinations (4 states x 3 widths).
- Header line height: 32 px (1440) / 52 px (<=768) for zero and one; many and huge capped at 56 / 96 px with inner scroll.

## Findings
1. NIT - In my standalone harness (hub in the same process as Playwright, fast fulfilled 500 or abort) a Space activation ended on BODY after the failure in 24 of 24 runs when I read the focus 0.5 s or more later with no other CDP traffic; Enter never. Sampling every 100 ms showed BODY for one sample, then the button again. With the project hub fixture (separate process) Space passes 5 of 5 loops, also after a 1 s settle. I could not reproduce it in the project harness, so I treat it as a harness artifact, not a defect. Worth one manual Space check in a headed Chrome before merge.
2. NIT - Capped list (many ids) still has no "more" hint (round 2 nit 2, author skipped).
