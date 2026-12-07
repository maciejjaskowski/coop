# Feature review 1: listener-stop-ux (5 tasks)

Verdict: APPROVED (no blocking findings; 4 low follow-ups).

Checks run: backend 616 passed, scripts 157, scripts/bridges 117, tach ok, UI file 34 passed (144 s).
Mutation (git archive copy, each twice, all killed both times): drop-stale-response removed -> stale test fails; more-hint render recheck removed -> 4 hint tests fail; failure message removed -> 3 failure tests fail.

## Per task
1. show-message-after-failed-listener-stop: meets Problem and Evidence (500 and network abort, en and pl, no message after success). Reusing `#resolve-save-error` (role=status, dismissable, 8 s, 44 px dismiss) is the right surface; screen-reader double announcement (`#listener-status` plus `#resolve-save-error`) is acceptable.
2. hint-that-more-listeners-exist: meets Evidence (20 listeners at 375 and 1440 px, en/pl, hidden when uncapped, hides after stops). Count only, no fade: Evidence says "count or a fade", allowed.
3. avoid-stopped-listener-reappearing: meets Evidence. Test uses a real held response fetched before the clear and checks one stop_listening line.
4. group-constants: done, UI file passes.
5. align-hand-over-stop-selector: Evidence line 1 is an explicit "or the difference is stated in agents/ui-inventory.md"; the choice is allowed. Justification holds: the hand-over stop has a two-click confirm and skip-note labels (`handover.stop/skip_stop/stop_silent/confirm_stop`), other tests assert those strings, and a shared selector would make flow tests ambiguous. Shared parts (data-agent, same POST body, touch size) are tested at 375 and 1440.

## Findings (all low, non-blocking)
1. Race, reordered responses (task 3). The memory entry is deleted by any response with a newer request number. If poll A (older number) is still in flight when poll B (newer) returns, the entry is gone and A's late response shows the stopped agent for one poll. Needs overlapping slow polls; a fix would clear the entry only when no older request is pending. Request numbering, a re-registered agent (shows at the next poll after the clear) and stop-all (same number for every agent) are otherwise correct.
2. Hand-over stop (`stopHandOverAgent`) does not use the guard (stated limit by the implementer). It calls `poll()` after the clear, but an interval poll already in flight can resolve later and show the agent once with an enabled hand-over button. Same defect class as task 3; the task Problem only names the thread stop, so not blocking. Suggest a follow-up task to record the sequence there too.
3. Stop all with several failures shows only the last failure in the toast (stated limit); the status region keeps all.
4. No test for the window resize recheck of the hint (only render-time recheck is killed by mutation).
