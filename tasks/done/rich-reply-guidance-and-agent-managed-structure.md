---
ui_principle: Compression
adr: [0022, 0030, 0033, 0048]
findings: [B-03, B-04]
severity: medium
---

# Rich-reply guidance in SKILL.md and agent-managed thread structure

## Problem
The app can show agreement status, awaiting-input flags, new sections, history, iframes, inline SVG and mermaid. But nothing asks the agent to use them. The agent is not told to keep Decisions and Open questions sections up to date, or to answer with a chart when a chart is clearer. The user then reads long prose and cannot see what is open and what was decided. Real agent behaviour could not be observed in this review.

## Evidence
- B-03: tasks/review_ui/screenshots/b-thread-top-1440.png
- B-04: tasks/review_ui/screenshots/b-thread-full-1440.png

## Acceptance criteria
- [ ] SKILL.md has a rule to keep a "Decisions" section and an "Open questions" section current, and to set awaiting_user_input when a question needs the user.
- [ ] SKILL.md says when to answer with a chart, iframe, SVG or mermaid (for example: more than 3 numbers to compare, a flow with more than 4 steps).
- [ ] An API path exists for the agent to rewrite a section's html (with automatic snapshot, see history-and-version-search).
- [ ] An eval or scripted check with a fake agent shows that following SKILL.md leads to those sections existing after a decision.
- [ ] GET /api/instructions returns the new rules (ADR 0022 proxies SKILL.md live).

## Test plan
- Backend (ADR 0022): GET /api/instructions contains the new rule text; (ADR 0030) the agent creates the Decisions section through the existing endpoint.
- Backend: awaiting-input set and cleared as in ADR 0033.
- Manual: run a real agent on a sample thread, record decisions and open questions, attach screenshots (not automatable, state it in the review).

## Notes
- Agent behaviour cannot be proven by unit tests. Ask the product owner for a small eval set.
- Section rewrite endpoint may need an ADR (today the agent edits section html through state.json or the section endpoints of ADR 0030; check which one applies before writing).

## Implementation
- New endpoint `PUT /api/section/html {doc, section_id, html, agent_id?}` (`src/interactive_docs/routes_comments.py`, `PutSectionHtmlRequest` and `HistoryEntry` in `models.py`): snapshots the previous html into the section's `history` as `{html, ts}`, sets the new html, bumps `version` by 1. Same html is a no-op. Empty previous html is not snapshotted.
- `adr/0048-section-html-rewrite-endpoint.md` (Status: Proposed, for human acceptance), indexed in `agents/architecture.md`.
- `SKILL.md`: the "edit directly" step now uses the endpoint; new steps 7 (keep "Decisions" and "Open questions" sections current, set `awaiting_user_input` through `POST /api/reply`, set `implementation_status`) and 8 (chart/SVG for more than 3 numbers, mermaid for a flow of more than 4 steps, SVG for drawings, iframe for small demos). The direct-file fallback for html is removed from `SKILL.md` and `agents/coop-api.md`; the endpoint is documented in `agents/coop-api.md`.
- Decisions taken (simplest default, product owner may change): endpoint is `PUT /api/section/html` and reuses the existing `history` `{html, ts}` shape; no history retention limit; section titles are exactly "Decisions" and "Open questions"; thresholds are the ones in the acceptance criteria; Open questions entries are removed (not struck through) when answered.
- Tests: `tests/test_section_html_rewrite.py` (ADR 0048, 0009), `tests/test_skill_rich_reply_guidance.py` (ADR 0022 served rules; scripted fake agent creates the sections through the ADR 0030 and 0048 endpoints; ADR 0033 awaiting set with reply then cleared). Full suite green.
- Not verified: real agent behaviour (manual run with a real agent and screenshots is not automatable here); no small eval set exists yet, ask the product owner.
- Rework: logic moved to `storage.rewrite_section_html`; the shared-note section is rejected with 400 (its text lives in `shared_note`, so the ADR 0041 diff flow cannot be bypassed); `_record_api_reply_metric` renamed `_record_agent_write_metric`; CONTEXT.md gained Rewrite section, Decisions section, Open questions section.

## Review

- Feature reviewer: approved.
- Code reviewer: approved.
- UI reviewer: approved.
- Merge commit: d8d7076.

### Follow-ups

- `coop-api.md` about line 101: the `agent_id` list needs a fix.
- A docstring has a doubled "(ADR 0048)".
