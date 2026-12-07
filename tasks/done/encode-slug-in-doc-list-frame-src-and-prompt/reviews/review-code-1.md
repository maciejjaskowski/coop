# Code review 1: encode-slug-in-doc-list-frame-src-and-prompt (commit 160a1ce)

Verdict: APPROVED

1. Diff: one JS line in index.html (frame.src uses encodeURIComponent(slug)), one doc line, one new UI test file. It matches the href on line 84. No other unencoded slug in a URL in index.html.
2. ADR 0051: slug in a URL is encoded; prompt() text is plain text (not HTML), so no escape is correct. No innerHTML change.
3. REVIEW_CODE/dev-practices: no new code comments in index.html or the test (module docstring only); no magic constants (test uses named constants); no env reads; no backend change, so coop-api.md and architecture.md flags are not affected. Test file name test_0051_slug_in_doc_list_frame_src.py matches ADR 0051.
4. Backend tests: 359 passed (outside sandbox; in sandbox 7 fail with PermissionError on socket bind, a sandbox limit).
5. Mutation: UI tests could not run here (playwright is not in the worktree .venv or upgrade .venv; the UI suite skips). I made a git archive copy and removed encodeURIComponent; the sed worked (line 165 reverted). The feature review ran this mutation with playwright and saw test_frame_src_uses_the_encoded_slug fail. I rely on that result.
6. Minor, no action: the prompt test passes before and after the change by design.
