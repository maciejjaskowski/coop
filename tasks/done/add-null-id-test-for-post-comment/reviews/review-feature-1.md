# Feature review 1: add-null-id-test-for-post-comment

Verdict: APPROVED

Evidence: tests/test_0044_comment_id_format_validation.py 19 passed; full backend suite (--ignore=tests/ui) 409 passed.

Criteria
- [x] No-id test posts without `id`, asserts 200, hex id returned, and id present in comments.jsonl.
- [x] Null-id test posts `"id": null`, asserts the same.

Mutation checks (git archive copy under $TMPDIR, worktree untouched)
- A: drop `exclude_none=True` -> null test fails, no-id test passes.
- B: validate `body.model_fields_set` (null treated as supplied) -> null test fails, no-id test passes.
- C: fixed id "fixed" -> both fail.
- D: dashed uuid (non-hex) -> both fail.
- F: stored line has a different id than returned -> both fail (plus 4 existing tests).

Findings
1. (Not a gap) The implementer worries the "without id" test cannot tell the null path from the missing path. It does not need to: the null test is the one that distinguishes (A and B fail only it), and the no-id test covers the missing-key path (C, D, F). Two tests, two paths. Accepted.
2. (Low, non-blocking) The no-id test overlaps the existing `test_absent_comment_id_is_generated_in_the_valid_format` (same request, weaker assertion). It adds the stored-and-hex checks, so it is still worth keeping; consider deleting the older one in a later cleanup.
3. (Low, non-blocking) "No API doc change (behavior already documented)" is only partly true: agents/coop-api.md lists `id?` as optional but never says an absent or null `id` gets a generated hex id. Optional one-line doc addition.
