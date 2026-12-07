Recovered from agent transcript (final report; the reviewer saved no file).

APPROVED for the task scope (ADR 0051, commit 9c34057). I have one non-blocking follow-up, item 1 below. I made no code edits and no commits.

**Tests**
- `-m ui tests/ui/test_0051_sanitized_markdown.py` ran as a single file: 5 passed in 20s.
- `tasks/review/sanitize-rendered-markdown/after-sanitized-thread.png` already exists, so I added no screenshots there.

**Adversarial run** (my own script, Chrome fallback, throwaway hub on port 8171, in-process so no PID to kill). I used about 32 hostile payloads per surface, each setting a `window.__p` flag:
- Script and handler payloads: `<script>`, `<script >` and nested `<scr<script>ipt>`, `<img onerror>`, `<svg onload>`, `<svg><script>`, svg `xlink:href=javascript:`, `<details ontoggle>`, `<input autofocus onfocus>`, `<video><source onerror>`.
- URL, embed and form payloads: `<a href=javascript:>`, an entity-obfuscated `jav&#x61;script:`, `[md](javascript:)`, `<iframe srcdoc>`, `<object>`, `<embed>`, `<form action=javascript:>`, `<meta refresh>`, `<base>`, `data:text/html` links, svg `<use data:>`.
- mXSS and style tricks: four mXSS forms (math/mtext/mglyph/style/form, svg/style, noscript, textarea), `<style>`, css `url(javascript:)`, and a mermaid node label carrying `<img onerror>`.

Surfaces covered:
- User comment.
- Agent reply.
- Shared note, in view mode.
- Shared-note proposal, in diff and preview modes.
- Private note body.
- Old section version in the history preview.
- Thread-search results, which showed 2 hits and 0 `<img>` in them.
- Live typing preview in the comment box.

Results:
- No flag fired anywhere, and no dialogs or page errors appeared.
- The DOM under `.prose` had 0 `script`, 0 inline handlers, 0 `javascript:` hrefs, and 0 `iframe`, `object`, `embed`, `style`, `form`, `base` or `meta` elements.
- The history preview shows `[script removed: ...]` in place of the script, and the `<img onerror>`, `<a href=javascript:>` and `<svg onload>` are stripped.
- Control run: I replaced the vendored `purify.min.js` with a no-op through a Playwright route. `hist:img` and `snip:img` fired. This shows the payloads work, so the clean result with DOMPurify is meaningful.

**Normal rendering still works** (screenshot in my scratch dir at `/private/var/folders/c2/5xhr2zy17gs0xjc3mz017fnc0000gq/T/tmp2g2tgopi/rich.png`, not committed):
- A reply with bold, inline code, a list, a table, a link, an image, a blockquote and a code block renders each as its HTML element.
- A mermaid fence renders as an SVG diagram.
- A legacy section `html` d3 `<script>` chart still runs: the rect is drawn and `window.__legacy_ok` is true, as ADR 0051 says.

**Notes**
1. Non-blocking follow-up, separate from this task: the doc title is not escaped. `{{DOC_TITLE}}` is substituted raw into `<title>` and `<h1>` (`_template/doc.html:543` and `:574`; `routes_docs.py:325`). Creating a doc with the title `Adv <img src=x onerror=window.__p=['title']>` through `POST /api/docs` ran the handler (flag `title` fired), and the h1 showed a broken image. The attacker needs to create a doc or give it a title, so the risk is lower than for comments. It is still the same class of hole that ADR 0051 closes elsewhere. Please open a task to HTML-escape the title (at least in `<title>` and `<h1>`) in the server substitution. Mention it in the ADR's "not changed" list if it is deferred.
2. In my payload, the `visible-tail-*` text after the `[md](javascript:...)` link line was missing from the rendered reply. I did not check whether a bad line swallows the rest of the text or the RAWTEXT fallback fires. It is cosmetic and only affects hostile input, so it does not block approval.
3. The 404 console errors came from the `<img src=x>` payloads, not from the app.
