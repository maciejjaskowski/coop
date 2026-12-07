# Feature review 1: log-pi-bridge-send-timing (HEAD e7658dc)

Verdict: CHANGES REQUESTED (criterion 2 is unmet and CAN be done on this machine; see below)

## Environment finding
The implementer's claim "pi is not installed" is wrong. pi 1.8.0 is at
`~/.nvm/versions/node/v25.6.1/bin/pi` (not on the default PATH; `start-pi-bridge.sh` sources nvm for this reason). pi is logged in and the provider answers.

## Criterion 1 (log fields): MET
Live run on throwaway hub 127.0.0.1:8241 (temp INTERACTIVE_DOCS_DATA, group `pi-timing`, doc `timing-probe`), bridge from this worktree at e7658dc:

    12:41:05 doc timing-probe: send timing total=8.056s first_record=0.497s response=0.498s agent_settled=8.055s spawned_process=True
    12:41:44 doc timing-probe: send timing total=4.292s first_record=0.076s response=0.076s agent_settled=4.292s spawned_process=False
    12:41:50 doc timing-probe: send timing total=0.000s first_record=n/a response=n/a agent_settled=n/a spawned_process=False   (pi child killed -> BridgeCrashed)
    12:41:50 ERROR doc timing-probe: pi process crashed: ... Broken pipe

- Format correct, line emitted once per send; `finally` also logs on BridgeCrashed; unreached stages print `n/a`.
- Rework (logger name constant in config.py, timings passed as argument) is clean; no `session.timings` left.
- Note: first_record is about equal to response (response is the first record). Acceptable, documented.

## Criterion 2 (reproduce 85-90 s delay, record cause): NOT MET
Implementer did not attempt it. My attempt: a fresh doc in a fresh group, first send (spawned_process=True) took only 8.1 s total, with spawn+response at 0.5 s and 7.6 s spent between response and agent_settled (provider/model time). The 85-90 s delay did NOT reproduce in this setup (simple prompt, no tool use, tiny doc). So the cause is not yet known. Candidate causes the timing lines now allow telling apart: spawn (first_record large with spawned_process=True), provider (agent_settled - response large), tools (same, with long doc / skill-prompt tool calls). The implementer should try a closer reproduction (copy of the pi-dev smoke doc content / larger doc, same skill prompt tool use, same hub-fetch behavior) and write the observed numbers and cause (or an honest "not reproduced, numbers: ...") in the task notes. A recorded negative result with numbers is acceptable if a reasonable closer attempt also fails.

## Tests
`.venv/bin/python -m pytest -q -p no:tach scripts/bridges` -> 51 passed (at HEAD e7658dc).

## Cleanup
Throwaway bridge and hub stopped by PID; port 8241 no longer answers. 8123/8161 untouched. Temp data in the dir named in /tmp/pitiming.dir (/tmp/pitiming.*). No code edited, nothing staged or committed.
