# Feature review 1: make-api-fetches-prefix-aware (task commit 862e387, merge a2b43c2)

Verdict: APPROVED (2 should, 2 nit; none blocking)

## Acceptance criteria
- [x] Every `fetch` of an `/api/...` route uses the path prefix. `rg` over `index.html`, `archive.html`, `_template/doc.html` finds no `fetch(` without `PATH_PREFIX`. Remaining absolute strings: the three `<link rel=icon href="/favicon.ico">` (rewritten by the head script, as in `prefix-aware-favicon-href`) and the `href="/api/instructions"`, `href="/archive"`, `href="/"` defaults that `data-route` rewrites.
- [x] Behind `/hubprefix` the three pages load, the list and the archive show docs, links stay in the prefix (real Chrome, see review-ui-1.md). Tests: 13 pass in `tests/ui/test_favicon.py`.
- [x] Without a prefix nothing changes: `PATH_PREFIX` is `""`; screenshots with and without prefix are byte-identical at 1440/768/375 (md5).
- [x] Template version and changelog: v103 history block added; upgrade is v102 (a2b43c2 merges upgrade 0d1cbae first, so no clash).

## Extra scope: justified?
Yes. Without these the pages still break behind a prefix, so the acceptance line "pages load a doc, a list and the archive" would fail:
- shared `/_template/...` script tags: without the prefix `escapeHtml` is undefined (the test asserts it).
- thread links, iframe `src`, nav links: they navigate out of the prefix to a 404.
All are the same one-line `PATH_PREFIX +` change. No regression without prefix (empty string).

## XSS check (`PATH_PREFIX` from `location.pathname`)
Tested in Chrome with prefixes `/"><img src=x onerror=alert(1)>` (Mount), and ``/a'b`c${1+1}``.
- Chrome percent-encodes `"`, `<`, `>`, space, backtick, `{`, `}` in the path, so `PATH_PREFIX` is `/%22%3E%3Cimg%20src=x%20onerror=alert(1)%3E`. Script src, thread link href, iframe src, nav hrefs all carry the encoded text.
- Result: 0 injected `<img>`, 0 dialogs, 0 console errors on landing/archive/doc; `escapeHtml` loaded; navigation stays inside the hostile prefix. `${1+1}` stays literal (template literal does not re-evaluate values).
- `'` is not encoded by Chrome, but all attributes are double-quoted, so it is inert.
- No escaping or validation exists in the code; safety rests on browser path encoding. See finding 1.

## Findings
1. (should) Protocol-relative prefix. A path starting `//host/...` gives `PATH_PREFIX = "//host"`, so `fetch`, the `document.write` script src and links go to another origin (script load = code execution). The hub itself returns 404 for `//evil.com/`, `//evil.com/archive`, `//evil.com/index.html`, `//evil.com/<slug>/doc.html` (checked on a raw socket), so it needs a reverse proxy that serves `//x/` as the page. Low likelihood, high impact because of the script tag. Cheap hardening: collapse leading slashes (`replace(/^\/+/, "/")`) when computing `PATH_PREFIX`, plus a hostile-prefix test (finding 2).
2. (should) No test covers a hostile prefix. The XSS safety above is unguarded. Add a UI test with a Mount at a prefix containing `"><img ...>` asserting no `img[src=x]` and `escapeHtml` is a function.
3. (nit) `document.write` is deprecated and blocks parsing; it is used only to keep script order. Acceptable for same-origin scripts; alternative is a `<base>`-free build of the src via `document.currentScript`. Not required.
4. (nit) POST paths (new thread, new group, archive/unarchive, comment) are rewritten but no test clicks them behind a prefix; the two tests exercise only GET fetches and links. Mutation check (see review-code-1.md) shows the GET paths are guarded.

## Other observations
- Fresh doc page logs one `404 /api/state?doc=<slug>` with and without prefix (same URL shape). Pre-existing, not caused by this task; the new test does not see it (it only waits two frames).
- Known limit kept: prefixes ending in `archive`, `index.html`, `doc.html` are mis-stripped (follow-up task exists).
- Tests run: `pytest -q -p no:tach --ignore=tests/ui` 448 pass; `-q scripts` 132 pass; `tests/test_0051_shared_escape_html.py` 4 pass (outside sandbox; inside the sandbox 7+1 socket tests fail with EPERM, unrelated).
