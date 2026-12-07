# Code review, round 1: tell-the-owner-when-hub-state-read-fails-during-hand-over (174e455)

Verdict: CHANGES REQUESTED

Checked against agents/REVIEW_CODE.md. Tests: `-q scripts/bridges` 113 passed, `tach check` OK, other failures are the known sandbox ones.

Findings
1. (low) Module docstring line in scripts/bridges/daemon.py (item 2, "empty note, or the hub refuses the proposal, or the bridge cannot read the hub state to check the request, the bridge posts a reply in") is one very long line. The surrounding text wraps at about 78 columns. Re-wrap it.
2. (low) Same as feature finding 1: the new path answers a request that may be stale. The docstring should say that the bridge answers without knowing the request is still open, so the behaviour is documented.
3. (info) Passed: no code comments added; no magic constants (`HAND_OVER_STATE_READ_REASON` is a named constant, used once; the `or type(e).__name__` fallback matches the existing path); no private cross-module imports; the test name carries `0056` and describes the behaviour; coop-api.md, architecture.md, CONTEXT.md do not describe this path (agree with the task note); `_is_open_hand_over` is now a plain query (cleaner).
4. (info) Mutation checks: all 4 mutants killed (twice each), see the feature review.
