# Code review 1: support-hand-over-request-in-bridges (commit e2eae6c)

Verdict: CHANGES REQUESTED

Rules from `agents/REVIEW_CODE.md`, checked on the diff.

## Pass
- No code comments added (module docstring only; the file already documents its flow there).
- ADR-numbered tests: six `test_0056_*` tests in `scripts/bridges/test_daemon.py`, named for ADR 0056. The file name `test_daemon.py` is per module, as for the existing 0056 tests.
- Cross-module use: `hub_client.py` gains two public methods used by `daemon.py`; no private cross-module access. `tach check`: all modules validated (scripts are excluded from tach).
- `agents/architecture.md`: no flag or section for this change; the ADR 0056 row is unchanged. In sync.
- `CONTEXT.md`: **Hand-over**, **Listener**, **Control line** are used. No new term needed.
- Tests: backend 501, scripts 144, bridges 108 pass. 7 mutants (other agents handled, no answer on failure, pause ignored, no propose, empty note accepted, crash not failed, wrong hand-over id) are all killed.

## Findings
1. (low, magic constants) `daemon.py` line `HAND_OVER_REQUEST_TYPE = "hand_over_request"` duplicates the hub's `hand_over.REQUEST_TYPE`; the existing code also writes `"stop_listening"` as a literal in `_handle_line`, so this follows precedent, but the `/api/state?doc=` route literal inside `HAND_OVER_PROMPT_TEMPLATE` is a hardcoded value. Move the route to a named constant or refer to the shared instructions.
2. (low, docs) `agents/coop-api.md`: the added sentence is appended in the middle of an existing paragraph and makes one very long line with a mid-sentence break (`Do not stop yourself: the owner stops the` ... `old listener`). Split it into its own paragraph. Content is correct and matches the code.
3. (low, docs) Module docstring of `daemon.py` numbers the cases 1 to 5 now; check that any other doc that cites "case 3" or "case 4" of this list still points to the right case (grep found none in `agents/`, so informational).
4. (medium, test gap) No test for `posted_own_reply` in a hand-over turn and none for a replayed old request (see feature review findings 1 and 2). The test fake `_NoteBridge` never sets `posted_own_reply`.
5. (low, test style) `_NoteBridge` copies the body of `FakeBridge.send`; extend `FakeBridge` with a configurable reply text instead of a second `send` implementation, and `test_0056_paused_doc...` reads the private `bridge._paused` (existing tests do the same; keep or expose a method).
6. (low, naming) `_handle_hand_over` swallows all exceptions with `except Exception`; consistent with the daemon's isolation rule, but the broad catch also hides programming errors in `_produce_hand_over_note`. The error is logged, so acceptable; no change required.
