# Feature review 1: disable-gfm-strikethrough-in-rendered-markdown (b7db910)

Verdict: APPROVED

## Checked
- Acceptance criteria met. New file run: 8 passed. test_0051_sanitized_markdown.py: 10 passed.
- Mutation (git archive copy under $TMPDIR, `mdRenderer.del` block removed): 7 of 8 new tests fail (only the table/task-list test passes, as expected). The tests catch the fix.
- Edge cases via renderMarkdown on the fixed copy:
  - `a ~ b ~ c` stays text; `` `~~code~~` `` stays `<code>`; fenced block with `~~blk~~` stays `<pre><code>`.
  - `~~**b** and `c`~~` gives `~~<strong>b</strong> and <code>c</code>~~`.
  - `~~a~~ ~~b~~`, `~~ a ~~`, `~~[l](url)~~` keep literal tildes; URL containing `~~z~~` is intact.
  - `~~a & <b> ~~`: `&` escaped; raw `<b>` passes sanitizer as before (existing behaviour, not caused by this change).
  - `~~~` alone is an empty code fence (standard markdown, unchanged).
- Comment, reply, shared note covered by tests; private notes use the same renderMarkdown() (15 call sites, only one marked.parse), so same result. Diff views use their own `<del>` from diffOps (intentional, unrelated).
- Screenshots (en/pl, 375/1440) exist.

## Findings (non-blocking)
1. `mdRenderer.del` reads `token.raw` and `this.parser` (marked v13+ token API). The sibling `mdRenderer.code` handles both old and new marked signatures because the CDN script is unpinned. With an old marked, `del` would throw. Consider a string-signature fallback or pin marked. Low risk with CDN latest.
2. No test for single `~` inside a code span or fence; probes pass, so only a coverage nicety.
