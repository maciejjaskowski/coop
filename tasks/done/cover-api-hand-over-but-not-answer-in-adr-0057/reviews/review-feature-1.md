# Feature review, round 1: cover-api-hand-over-but-not-answer-in-adr-0057

Verdict: CHANGES REQUESTED

Checked: ADR 0057, the harden task, grep of all docs. The pytest file passes (4 passed).

Met:
- ADR 0057 stays `Status: Proposed`.
- Context lists `POST /api/hand-over` as owner-only (four endpoints) and says `POST /api/hand-over/answer` is not owner-only (the agent calls it).
- Decision says four endpoints call the check, and `/answer` does not.
- Open question 3 says "the four". The ADR links to ADR 0056.
- `tasks/todo/harden-owner-only-endpoints.md` Problem and Acceptance text match the ADR.
- `agents/architecture.md` line 57, `agents/coop-api.md` line 235 and `tasks/todo/apply-owner-request-marker-to-put-agent-instructions.md` list no endpoints, so they are consistent.

Findings:
1. ADR 0057 line 20 (option B in "Options considered") still says "used by all three endpoints". Context, Decision and Open questions now say four. Change it to "all four endpoints" (and check that option text does not name the three endpoints elsewhere).
