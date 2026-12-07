# UI review, round 2: show-danger-colour-and-announce-armed-hand-over-stop (commit b01fc1e)

Verdict: APPROVED

Method: real Chrome via `scripts/ui_review_env.sh`, throwaway hub, one pending hand-over for agent-old, en and pl, widths 1440/1280/768/375. A temporary test file did the matrix and was deleted after. Scratch screenshots (armed-<lang>-<width>.png, armed-focus-*): /tmp/claude/r2shots/. The armed look is unchanged from round 1 (screenshots-ui1/), so none were added to the repo.

Test files (one at a time): test_0056_armed_hand_over_stop_is_danger_and_announced.py 24 passed; test_0056_hand_over_thread_to_a_fresh_agent.py 17 passed; test_0011_0056_stop_agent_from_the_thread.py 21 passed.

## Round 1 findings
1. Click elsewhere / Tab away / Escape did not disarm: FIXED. Each gives armed=false and an empty live region at once. A language switch keeps it armed and re-announces in pl (intended exemption).
2. Focus lost after timer disarm: FIXED. After 5.6 s the rebuilt button is document.activeElement. Escape also keeps focus on the button.
3. Focus ring nit: unchanged, accepted.

## Checks (all pass)
- Colour: text and border rgb(185,28,28) in all 8 combinations; contrast 6.47:1 on the first opaque ancestor (white).
- Live region: set when armed (en "Stop agent-old now? Click again to confirm", pl equivalent), empty when unarmed.
- Touch target: 44 px high at 768 and 375, 26 px at >=1280.
- No horizontal overflow in 8 combinations (pl at 375: 343 px wide, right edge 359 of 375).
- Focus stays on the button after arming; focus is visible.
- 5 s timer disarms.
- Second click on the armed button sends the stop.

## Nits (no change needed)
1. After a click elsewhere, focus is on BODY (the user clicked there; expected). After the confirmed stop, focus is on BODY because the button is removed; same as before, out of scope.

Limitations: no real screen reader; no dark mode exists in the template.
