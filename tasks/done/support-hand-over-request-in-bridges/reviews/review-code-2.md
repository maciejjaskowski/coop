# Code review 2: support-hand-over-request-in-bridges (rework commit 15121ac)

Verdict: APPROVED

Rules from `agents/REVIEW_CODE.md`, checked on the rework diff.

## Pass
- Round-1 findings 1 (route literal), 2 (paragraph), 4 (test gaps), 5 (`_NoteBridge` copy) are fixed. Finding 3 was informational; finding 6 needed no change.
- Magic constants: `STATE_ROUTE`, `HAND_OVER_PENDING_STATUS`, `HAND_OVER_POSTED_OWN_REPLY_REASON` are named. Note `"pending"` duplicates the hub's `hand_over.PENDING` value; the bridge is a separate script module that does not import the hub, so a local constant is acceptable.
- No new code comments. Tests named `test_0056_*`.
- Cross-module: only public `HubClient.open_hand_over` and `STATE_ROUTE` are used. `tach check` passes.
- `_is_open_hand_over` fails closed (log and skip) on a read error; consistent with the daemon's isolation rule.
- Mutation checks on a `git archive` copy under `$TMPDIR`, each run twice: remove own-reply check -> `test_0056_own_reply_...` fails; remove open-request check -> `test_0056_answered_hand_over_...` fails. Baseline 14 `-k 0056` tests pass.
- Suites: backend 501, `scripts` 146, `scripts/bridges` 110 pass.

## Findings (non-blocking)
1. (low) The own-reply mutant also hit the identical `if reply.posted_own_reply:` line in the comment path (same text, sed matched both); the hand-over test alone kills it, so the verdict stands.
2. (low) `open_hand_over` fetches the whole `/api/state` payload for one field. Acceptable at this call rate (one per own hand-over request).
