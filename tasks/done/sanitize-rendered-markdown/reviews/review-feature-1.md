Recovered from agent transcript (final report; the reviewer saved no file).

VERDICT: APPROVED. I have 3 non-blocking notes below.

Checked against 87cdfe7..9c34057 in /Users/maciej.jaskowski/Projects/coop-worktrees/sanitize-rendered-markdown.

Acceptance criteria
- All six criteria are met.
- Markdown sink: `renderMarkdown()` (_template/doc.html:761) sanitizes through `sanitizeHtml()`. This covers comment and reply bubbles (831), the live preview (1035/1053), notes (1201), and proposals and action previews (2012/2039).
- Version previews: `scriptsAsText()` (1425) parses with `DOMParser`, turns `<script>` into text, then sanitizes. The `<script >` variant is handled because the DOM parser does the matching, not a regex.
- Search snippets and the diff view use `escapeHtml` and `htmlToText`. They are not raw HTML sinks.
- Task rows and ToC titles use `escapeHtml`.
- A new ADR 0051 has status Proposed and records the allow-list and library choice. The ADR matches the behaviour: version 54, `FORBID_TAGS` and `FORBID_ATTR` as written, `purify.min.js` vendored at `/_template/vendor/`, and the live section `html` left as agent-owned.

DOMPurify config
- Sound. It uses the html+svg profiles, with `svgFilters` off. It forbids `style`, `form`, `textarea`, `select`, `option` and the `style` attribute.
- DOMPurify defaults already block `javascript:` URLs, event handlers, `iframe`, `meta`, `srcdoc`, `formaction` and `data:` URLs outside `img`. They also block `<use>` with an external href, and mXSS through SVG/MathML namespace checks.
- The fallback for an unbalanced raw-text tag is also sanitized (line 771).
- If purify failed to load, `DOMPurify` would be undefined and rendering would throw. That fails closed.

Vendored file
- `_template/vendor/purify.min.js` has the header `DOMPurify 3.5.1 ... github.com/cure53/DOMPurify/blob/3.5.1/LICENSE`. The size is 31296 bytes and the sha256 is a13be6d8a4a810f42894a3112b219d642e403146100afee22d923a0ae9476d64.
- I could not compare it with the upstream bytes. The sandbox denied cdn.jsdelivr.net. The implementer should note the upstream hash in the commit or ADR so it can be verified.

I could not run the tests. The review environment has no `playwright` module, so `tests/ui` skip. I read test_0051_sanitized_markdown.py instead. It covers `<script>`, `onerror`, `javascript:` links and the `</script >` variant in a comment, a reply, a version and a search result, plus a normal-markdown regression. Its coverage matches the test plan.

Non-blocking notes
1. `_template/doc.html:1868`: the section tab button renders `${t.title}` unescaped, in an `onclick="...'${s.id}','${t.id}'"` string. Ids at 1524 and 3030 are interpolated the same way. This is a pre-existing sink that does not use `renderMarkdown`, so it is out of this task's scope. Open a follow-up task to `escapeHtml` the title and validate the ids.
2. Live section `html` still runs `<script>`. This is deliberate for d3 charts and the ADR documents it. A user-authored direct edit of a section's HTML is therefore still trusted. Say so in the ADR consequences if that is not already clear.
3. DOMPurify has `SANITIZE_NAMED_PROPS` off, so a comment with `<input id=...>` or `name=...` could clobber page ids or globals. `SANITIZE_DOM` is on by default, which covers the common cases. Consider `SANITIZE_NAMED_PROPS: true` or `FORBID_ATTR: ["id","name"]` as a hardening follow-up.
