# Feature review 2: persist-drafts-across-reload (rework dce85eb on ff172b9)

Verdict: APPROVED (two optional nits).

Not run: UI suite (playwright is not installed in this worktree venv). Judged by reading.

## Review 1 items
1. FIXED. discardDraftIfSent now cancels the pending save only when the box is gone or its trimmed value equals the sent text. Typing during an in-flight send keeps its timer, and pagehide still flushes it. Case check: stored draft equals sent text and box differs -> stored draft deleted, newer text saved by the surviving timer. Correct.
2. FIXED. storedDrafts returns {} unless the value is a plain object (null, array, string, number all handled). Unparseable JSON is already caught. discardDraftIfSent also checks typeof draft === "string".
3. FIXED. New UI tests: typing during in-flight send, failed send then reload (box and one failed bubble return; after the route is removed both clear and a reload shows an empty box), five corrupted values, unavailable localStorage (getter throws).

## ADR 0052
- Trimmed-equality deletion and "pending save cancelled only when box cleared or gone": stated, and matches code.
- Sensitive-mode question: now one clear question: memory only (feature gives nothing on reload there) and the Outbox follows the same rule; answered together. Good.
- Duplicate-after-reload consequence (text in restored box and failed bubble; second Send would duplicate): honestly documented as follow-up. Note: postCommentText dedups only while the entry is not yet sent, so the warning is right for the delivered-then-resent case and the ADR wording is acceptable.
- agents/coop-api.md documents the drafts config. Consistent.

## In-flight test: is it meaningful?
tests/ui/test_0017_persist_drafts.py test_text_typed_while_send_is_in_flight_survives_reload. It holds /api/comment, types more text (this re-arms the 300 ms timer), then releases the request. With the old code, delivery before the timer fires cancelled the timer, so the added text was lost and the test fails; with the fix it passes. So it does catch the regression, but only if delivery ends inside the 300 ms window. Local hub delivery takes a few ms, so it is realistic. If delivery were slow, the timer would fire first and the test would pass on old code too (a false pass, never a false fail).
Optional hardening (nit A): make the window deterministic, for example install page.clock before typing and advance time only after the release, or raise INTERACTIVE_DOCS_DRAFTS_SAVE_DEBOUNCE_MS for this test. Nit B: the `while not held: wait_for_timeout(20)` loop has no timeout; use page.expect_request or a bounded loop so a failure does not hang the suite.

Not a blocker. Next step for the owner: run the UI suite green and answer the sensitive-mode question.
