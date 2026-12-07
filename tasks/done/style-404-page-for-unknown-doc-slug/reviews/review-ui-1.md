# UI review, round 1: style-404-page-for-unknown-doc-slug (commit bdac3e1)

Method: throwaway pytest in $TMPDIR using a copy of `tests/ui/conftest.py` (throwaway hub on an ephemeral port, real Chromium via Playwright installed to a temp dir because the repo venv has no Playwright; the repo UI tests skip there). Screenshots: `$TMPDIR/s404_shots/{375,768,1440}.png`, `*-focus.png`, `offline.png`. Hubs 8161/8123 not touched.

| Check | 375 | 768 | 1440 |
|---|---|---|---|
| Status | 404 | 404 | 404 |
| Horizontal overflow | none | none | none |
| Content centered, readable | yes | yes | yes |
| Link size (px) | 157x36 | 157x36 | 157x36 |
| Keyboard: first Tab lands on the link | yes (browser focus ring, auto 1px blue) | yes | yes |
| Click goes to `/` ("Interactive docs") | yes | yes | yes |

Contrast: white on indigo-600 button 6.29:1; indigo-600 "404" label on slate-50 6.01:1; slate-500 body text on slate-50 4.55:1 (passes AA, just).

Console: one entry per load, "Failed to load resource: 404". It is the document itself with status 404; no script errors.

CDN offline (Tailwind blocked): page is unstyled but readable; heading, text and a default blue underlined link (119x18 px) still work. Reasonable; the task lists it as known limitation. No inline fallback style.

Principle check (REVIEW_UI.md): At first glance - page names the problem. No surprises - link text says where it goes. Touch target - violated at touch widths (below). View utilization - not applicable for an error page.

Findings
1. (blocking) Touch target principle: the "Back to all threads" link measures 157x36 px at 375 and 768 px. The principle needs at least 44x44 at widths <= 768. Raise the height (for example `py-3`, which gives about 44 px, or `min-h-11`). Desktop (24 px minimum) passes.
2. (non-blocking) Visible focus relies on the browser default ring. It works, but is thin on the indigo button; consider `focus:ring` classes to match other pages. Optional.
3. (non-blocking) `/<slug>/` and `/<slug>` still return raw JSON in a browser (see feature review finding 2).
4. (non-blocking) Spec says "same look as the doc list": the list uses `h-screen overflow-hidden` layout and a left-aligned header; this page is a centered card with the same palette. Acceptable.

Verdict: CHANGES REQUESTED
