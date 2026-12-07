---
ui_principle: No lost communication
adr: [adr/0056-agent-control-from-the-ui.md]
findings: []
severity: low
---

# Fetch only the hand-over field in open_hand_over

## Problem
HubClient.open_hand_over reads the whole /api/state payload to use one field. Fine at the current rate (one call per own hand-over request), wasteful if the payload grows.

## Evidence
- Reviews of `support-hand-over-request-in-bridges` (feature 2 finding 1, code 2 finding 2), reports in `tasks/done/support-hand-over-request-in-bridges/reviews/`.

## Acceptance criteria
- [ ] open_hand_over uses a narrow route or the payload cost is bounded; behaviour is unchanged.

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation
- New route `GET /api/hand-over?doc=<slug>` in `src/interactive_docs/hand_over.py`: returns `{"hand_over": <view or null>}`; 400 without `doc` or with a bad slug, 404 `unknown doc`.
- `HubClient.open_hand_over` reads this route (`HAND_OVER_ROUTE`) instead of `/api/state`. Side benefit: no whole-state build and no "mark replies read" side effect from the bridge.
- `agents/coop-api.md` documents the route. The hand-over prompt still points the agent at `/api/state` (it needs the full state).
- Tests: `tests/test_0056_hand_over_to_a_fresh_agent.py` (route returns the view or null; refusals), `scripts/bridges/test_daemon.py::test_0056_open_hand_over_reads_the_narrow_route_not_the_whole_state`. Mutation-checked on a `git archive` copy (3 mutants, each twice): revert client to state route, route returns null, drop unknown-doc 404.
- Open questions: none. Limits: the route is not in the UI; no auth change (ADR 0008).

## Review
Round 1: feature APPROVED, code APPROVED. Reports (batch-level, shared by the 5 tasks of `bridge-hand-over-hardening`): `tasks/done/bridge-hand-over-hardening/reviews/` (review-feature-1.md, review-code-1.md). UI N/A (no markup change).
Findings (all low, filed as follow-up `harden-hand-over-route-tests-and-docs`): no test for "no mark-read side effect"; ADR 0056 does not mention the new route; hub_client.py docstring one long line; ValueError catch inconsistent with sibling POST routes (nit). Mutants killed: 5.
Outcome: merged.
