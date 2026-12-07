# Code review 3: stop-agent-from-the-thread (commit 5535331), per agents/REVIEW_CODE.md

Verdict: CHANGES REQUESTED (tests only; feature code is fine)

## Checklist
- Comments in code: none added (diff checked). OK.
- Magic constants: the new test constants are named (`FOCUS_LOOP_RUNS`, `POLL_INTERVAL_MS`, `POLLS_TO_WAIT`, `POLL_WAIT_MS`); no new literals in the template. OK.
- t() keys: `listeners.stopped` and `listeners.stop_failed` are literal in `announceListenerStatus`, present in en and pl. OK.
- Docs: `agents/ui-inventory.md` section 18 lists both keys, `#listener-status` and the focus rule. `agents/coop-api.md` and `agents/architecture.md`: no API or flag change, in sync. OK.
- Test file name `test_0011_0056_stop_agent_from_the_thread.py` matches ADR 0011 and 0056. OK.
- Round 2 nits: mark built with class `doc-listener` and fallback removed; `catch {`; poll wait named. FIXED.
- Code logic: `hadFocus` is read before the button is disabled; restore after fail, move after success; announcement before focus. Correct.

## Mutation check (git archive copy under $TMPDIR)
- Remove `moveFocusAwayFrom` focus call: 2 focus tests fail. Good.
- Remove the focus restore on failure (`else stopButtonOf(agentId)?.focus()`): `test_focus_returns_to_the_same_button_after_each_failed_stop` still PASSES (4 of 4 runs). Mutation survives.
- Cause: the test reads `document.activeElement` at the instant the button is re-enabled; Chrome blurs the disabled button one frame later, so the check runs before the loss shows. Same weakness in `..._after_each_stop_with_others_remaining`.
- With `page.wait_for_timeout(300)` before the assert (only in the copy) the mutated build fails with `BODY != agent-one` and HEAD passes (also with 1000 ms).

## Findings
1. MUST - Make the two focus-loop tests detect a lost focus: let the page settle before reading (for example two `requestAnimationFrame` ticks via `page.evaluate`, or `expect`-style polling that must hold for a short named duration, `FOCUS_SETTLE_MS`). Re-run the mutation (restore removed) and confirm the failed-stop test fails.
2. NIT - `test_stop_result_is_announced_in_a_status_region` covers en only; the pl texts are verified by me in real Chrome but not by a test. Add one pl assertion (the `browser` fixture is already used by `test_polish_labels`).
