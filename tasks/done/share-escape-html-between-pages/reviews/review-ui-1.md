# UI review 1: share-escape-html-between-pages (commit 919e26c), per agents/REVIEW_UI.md

Method: throwaway pytest in $TMPDIR (repo tests/ui conftest hub fixture, Chromium). Threads titled `<script>window.__x=1</script>"q'`, `<img src=x onerror=...>`, `Tom & "J" it's <b>b</b>`. Console and page errors collected.

Results:
- Doc list (/): all titles shown as literal text; no injected elements; flags not set; no console errors. screenshots/ui1-list.png
- Archive (/archive), script-title archived: literal text. screenshots/ui1-archive.png
- Doc page (/<slug>/doc.html), img-title thread: loads, `escapeHtml` is a function, escapes correctly, flag not set, no ReferenceError. screenshots/ui1-doc.png
- Failed script load (escape-html.js request aborted): doc page logs `escapeHtml is not defined` and sections do not render; list shows no cards. screenshots/ui1-doc-script-blocked.png, screenshots/ui1-list-script-blocked.png. Needs the hub to serve the page but fail the script; same dependency as purify.min.js. Not blocking (see review-code-1.md).
- Existing UI tests: titles_in_doc_list_and_archive 2 passed; sanitized_markdown 10 passed (one file at a time).

No visual change; no layout, timing, or control change. One extra tiny same-origin synchronous script; no perceived performance change.

Verdict: APPROVED
