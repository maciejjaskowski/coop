---
ui_principle: No surprises
adr: [adr/0057-owner-request-marker-for-owner-only-endpoints.md]
findings: []
severity: medium
priority: P2
---

# ADR 0057 must cover /api/hand-over but not /api/hand-over/answer

## Problem
ADR 0057 (Proposed) must list POST /api/hand-over as owner-only (needs the owner request marker). It must not list /api/hand-over/answer, because the agent calls it.

## Evidence
- [ ] ADR 0057 names /api/hand-over and states /api/hand-over/answer is excluded.
- [ ] harden-owner-only-endpoints task text matches.
- [ ] The human sets Accepted; the agent does not.

## Acceptance criteria
- Finding from the hand-over review.

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation
- ADR 0057 (still Proposed) now lists `POST /api/hand-over` as owner-only (four endpoints) and states `POST /api/hand-over/answer` is excluded because the agent calls it. Added a link to ADR 0056.
- `tasks/todo/harden-owner-only-endpoints.md` text matches.
- Test: `tests/test_cover_api_hand_over_adr_0057.py` (4 tests: inclusion, exclusion, Proposed, task text).
- Ran: pytest (655 passed, tests/ui ignored), `tach check` OK.

## Review
- Feature review: round 1 CHANGES REQUESTED (1 finding), round 2 APPROVED.
- Code review: round 1 CHANGES REQUESTED (3 findings: weak answer-exclusion test, untested Decision section, substring status test), all fixed in 3ecb802; round 2 APPROVED.
- UI review: N/A (no markup).
- Outcome: merged. Reports in `tasks/done/cover-api-hand-over-but-not-answer-in-adr-0057/reviews/`.
