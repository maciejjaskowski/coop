# UI review 1: hand-over-stop-and-armed-test

Verdict: CHANGES REQUESTED

## Findings
1. MEDIUM (No surprises / Honest status). A failed hand-over stop is silent. When `POST /api/listeners/clear` returns 500, `stopHandOverAgent` keeps the agent (correct) but shows no toast and no message. `#resolve-save-error` stays empty at 1280 en and 375 pl (screenshots-ui1/handover-stop-fail-375-pl.png, handover-stop-fail-1280-en.png). The list stop (`stopListener`) shows "Agent a1 was not stopped" / "Nie udalo sie zatrzymac agenta a1" in the same case. Fix: on `!response.ok` call `setResolveSaveError(t("listeners.stop_failed", {agent}))` like `stopListener`. The test plan has no failed-stop test: add one. A thrown `fetch` (network down) is also unhandled in `stopHandOverAgent` (no try/catch). Code reading only; not run.
2. LOW. `poll()` called by `stopHandOverAgent` also starts its own `setTimeout(poll)` chain (the implementer noted this; pre-existing). Each hand-over action adds one more poll chain. Not caused by this batch.

## Verified OK (real Chromium via scripts/ui_review_env.sh, throwaway hub)
- Hand-over stop, armed click then second click, with the first state response held and released after the stop: agent stays hidden. 1440/1280/768/375 x en/pl (8 runs). Armed button keeps focus; no horizontal overflow; no console errors. Screenshots: armed-*.png, stopped-*.png.
- List stop with reordered state responses (newer released first, older after): agent stays hidden, other agent stays. 1280 en and 375 pl.
- Quick stop of two agents in succession: both hidden. Agent that registers again after a stop reappears at the next poll.
- Hub restart (stopped, restarted on same port): polling resumes, new listener appears, stop after restart works, no re-show in a 6 s timeline (sampled every 50 ms). No console errors besides expected ERR_CONNECTION_REFUSED.
- Failed list stop (500): agent kept, toast shown in en and pl.
- Not tested: 768 and 1440 for list-stop/failure/restart scenarios (only 1280 en and 375 pl); focus ring on the list stop was not measured separately.

## Test runs
- tests/ui/test_0011_0056_stop_agent_from_the_thread.py: 39 passed.
- tests/ui/test_0056_armed_hand_over_stop_is_danger_and_announced.py: 24 passed.
