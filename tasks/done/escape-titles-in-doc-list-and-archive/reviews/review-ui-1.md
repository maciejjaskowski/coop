# UI review round 1: escape-titles-in-doc-list-and-archive (commit 46e9377)

Verdict: APPROVED

## Method
- New UI test file alone: `-m ui tests/ui/test_0051_titles_in_doc_list_and_archive.py -rs` -> 2 passed, 0 skipped (Chrome via Playwright).
- Throwaway hub on port 8197, temp INTERACTIVE_DOCS_DATA, stopped by PID. Seeded titles: `<img onerror>`, `<svg onload>`, `</title><script>`, `Tom & "Jerry" it's <b>fine</b> &amp; once`, a normal title, and a long title (3 hostile docs in the list; the plain, normal and long docs archived).
- Widths 375 and 1440 for `/` and `/archive`.

## Results
- No payload ran: window.__a/__b/__c all undefined, no dialogs, 0 injected img/svg/script/b elements in #list at both widths on both pages.
- Titles show as literal text (screenshots). The `&amp;` and `<b>` in the plain title stay literal, no double or missing escape.
- Page `<title>` is unchanged ("Interactive docs", "Archived threads").
- Card layout: titles and slugs wrap, no clipping. Archive page: no horizontal overflow at either width.
- Doc list at 375: documentElement scrollWidth exceeds viewport. Cause is the existing two-pane layout (sidebar plus right pane "Select a thread"), identical at 1440; not touched by this diff. Not a regression, noted only.
- Diff touches only escaping in index.html and archive.html (title, slug, group, agent_id, data attributes, href via encodeURIComponent); no style changes.

## Screenshots
- ../r1-doc-list-375.png
- ../r1-doc-list-1440.png
- ../r1-archive-375.png
- ../r1-archive-1440.png
