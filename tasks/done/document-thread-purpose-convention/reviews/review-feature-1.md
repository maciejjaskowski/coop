# Feature review 1: document-thread-purpose-convention

Commit 6c4ff1f. Verdict: APPROVED

## Acceptance criteria
- coop-api.md "Shared note": PASS. Rule sentence plus an example note.
- SKILL.md: PASS. Section 7 bullet "Shared note purpose" (served by /api/instructions; test confirms).
- pi_skill_prompt.md: PASS (unchanged is correct). It does not mention the shared note. It sends the agent to `{HUB_URL}/api/agents.md`, and routes_docs.py `get_agents_md` serves agents/coop-api.md with the address rewritten. The rule reaches pi agents through that route. The task file records this.
- Same wording: PASS. The identical sentence is in SKILL.md and agents/coop-api.md (tests assert it verbatim). CONTEXT.md and prd.md paraphrase it and say the same thing: one plain sentence, first non-heading line.
- Example: PASS. The example is inside agents/coop-api.md.
- prd.md and CONTEXT.md: PASS. Both name the convention where they describe the thread bar purpose.

## Real behaviour check
_template/doc.html `purposeLineOf()` (about line 3750) takes the first non-empty line that does not match MARKDOWN_HEADING and cleans its markdown. So the rule matches the code. It falls back to the first line when the note is only headings. The rule does not mention that fallback, which is acceptable.

## Tests
`.venv/bin/python -m pytest -q -p no:tach tests/test_thread_purpose_convention_docs.py tests/test_skill_rich_reply_guidance.py tests/test_agents_md_endpoint.py`: 7 passed.

## Nits (not blocking)
- The comment at _template/doc.html line 540 still says "first non-empty line of the shared note". It is stale next to the code, but it is outside this task's scope.
- No new UI test, as the implementer said. The plan listed one. Existing tests in tests/ui/test_sticky_thread_header_and_toc_scroll_spy.py (for example the purpose line markdown test and the heading-skipping `PURPOSE_MARKUP_NOTE`) cover the behaviour. I did not run the UI tests.
- No other changes. Only the CSV row removal and the task-file note are bookkeeping.
