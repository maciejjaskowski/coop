---
ui_principle: View Utilization
adr: []
findings: []
severity: low
---

# Document the convention: the first non-heading line of the shared note is the purpose

## Problem
The sticky thread bar shows a one-line purpose. It is the first non-heading line of the shared note, cleaned of markdown. Agents do not know this, so the purpose depends on how they write the note.

## Decision (product owner, 2026-12-06)
- Option B: keep the first non-heading line fallback (no code change) AND add a convention in the agent instructions: the first non-heading line of the shared note is the purpose.
- Not chosen: A (no convention), C (separate purpose field; would need an ADR).

## Acceptance criteria
- [x] `agents/coop-api.md`, section "Shared note", states the convention: the first non-heading line is one plain sentence that says what the thread is for; no markdown in it.
- [x] `SKILL.md` (served by `GET /api/instructions`; the agent skill) states the same rule in the part that tells the agent how to write the shared note.
- [x] `scripts/bridges/pi_skill_prompt.md` (the bridge onboarding text) states the same rule, if it covers the shared note. If it does not, say so in the commit.
- [x] The three texts use the same wording for the rule.
- [x] An example doc or fixture follows the convention.
- [x] `agents/prd.md` and `CONTEXT.md` name the convention where they describe the thread purpose.

## Test plan
- Backend test (like `tests/test_skill_rich_reply_guidance.py`): `GET /api/instructions` contains the convention text.
- A test that `agents/coop-api.md` contains the same sentence.
- UI: a doc whose shared note follows the convention shows that first line in the sticky bar.

## Notes
- Was `decide-thread-purpose-line-source`. Evidence: feature review 1 of `sticky-thread-header-and-toc-scroll-spy`, finding 3.

## Implementation
- `agents/coop-api.md` ("Shared note") and `SKILL.md` (section 7, "Shared note purpose") state the same rule with identical wording; `agents/coop-api.md` also has an example note.
- `scripts/bridges/pi_skill_prompt.md` does not cover the shared note (it points to `/api/agents.md`, which serves `agents/coop-api.md`), so it is unchanged.
- `CONTEXT.md` (Thread bar) and `agents/prd.md` (sticky bar paragraph) name the convention.
- Tests: `tests/test_thread_purpose_convention_docs.py` (instructions and `agents/coop-api.md` contain the rule). No new UI test; existing UI tests already cover the purpose line.

## Review
- Feature review: APPROVED (tasks/done/document-thread-purpose-convention/reviews/review-feature-1.md)
- Code review: APPROVED (tasks/done/document-thread-purpose-convention/reviews/review-code-1.md)
- UI review: skipped because no UI files changed.
