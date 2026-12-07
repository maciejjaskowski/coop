# UI review 1: declare-favicon-link-in-pages (commit 5427fa4)

Verdict: APPROVED

The change is not visual. It adds one `<link rel="icon">` tag to three page heads. I still checked it in a real browser (Chromium via Playwright) on a throwaway hub (port 18471, temp data dir, stopped by PID after the run). Pages: landing, doc, archive, 404. Widths: 1440, 1280, 768, 375.

## Findings
1. PASS - Landing, archive and doc pages each have exactly one `head link[rel~=icon]` with type `image/svg+xml` and href `/favicon.ico`, at all 4 widths.
2. PASS - No response with status 400 or higher for a favicon URL in the network log, on any page or width. Headless Chromium does not fetch the tab icon by itself, so the test also fetches the href (see `tests/ui/test_favicon.py`, 200).
3. PASS - The 404 page is a bare JSON body (`{"error":"not found"}`), not HTML. It has no head and no link. This is expected and gives no failing request. No change needed.
4. PASS - No layout change. The diff to each page is one head line, which cannot change layout. Screenshots look normal at all widths.
5. NOTE (not caused by this commit) - Landing page at 375 px has a small horizontal scroll: the title and the "Sensitive information" badge crowd each other in the header. The commit does not touch body markup. It may be worth a separate task.
6. NOTE - Tab icon in Chrome, Firefox and Safari is still a manual check (acceptance criterion). Headless cannot show it. The absolute href has a path-prefix limit, which is documented in the v74 changelog.

## Screenshots
`tasks/review/declare-favicon-link-in-pages/screenshots/{landing,doc,archive,404}-{1440,1280,768,375}.png`
