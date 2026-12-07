# Feature review 1: encode-slug-in-doc-list-frame-src-and-prompt (commit 160a1ce)

Verdict: APPROVED

## Findings
1. Criterion 1 (frame.src uses encodeURIComponent(slug)): met. index.html line 165. It matches the href on line 84.
2. Criterion 2 (prompt() uses group consistently): met, no change needed. The server slugifies the group (groups.py:86, routes_docs.py:265), and prompt() shows plain text, not HTML. Encoding the text would show wrong text. The new test checks the prompt text. The `${group}` on line 302 is the only prompt use of a group or slug.
3. Criterion 3 (normal slugs unchanged): met. encodeURIComponent leaves normal slug characters (a-z, 0-9, "-") as they are. The other prompt, "Group name:", is static.
4. Tests: the UI file passes (2 passed, 14s). Mutation on a git archive copy (encodeURIComponent removed): test_frame_src_uses_the_encoded_slug fails, the prompt test passes. The new test does catch a regression.
5. Docs: agents/ui-inventory.md is updated. Screenshot is present. The task note about mocking /api/docs is honest and fine.
6. Minor, no action: the prompt test passes before and after the change by design (it guards the "no change" claim).
