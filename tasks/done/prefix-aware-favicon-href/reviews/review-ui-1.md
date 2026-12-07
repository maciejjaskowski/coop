# UI review 1: prefix-aware-favicon-href (commit d3189ff)

Verdict: PASS. The change is a head script only.

## Evidence
- Screenshots of hub, archive and doc page at 375, 768 and 1440 px, new commit: `screenshots/` here. Same flow on `git archive HEAD~1` was rendered to compare: byte-identical for 8 of 9. The 768 px doc page differs by bytes only (stable per commit: 96ff906e vs 71ec4f15); viewed side by side, layout and text are identical, so this is sub-pixel antialiasing.
- Console and page errors: hub and archive pages: none at all three widths. Doc page: one 404 for `/api/state?doc=visual-check` (the test doc has no state yet); identical on the base commit, unrelated to the change.
- Tab icon: href resolves to `/favicon.ico` without prefix and `<prefix>/favicon.ico` with prefix; fetch returns 200 (test_favicon.py, 9 passed). Headless Chrome does not request the tab icon by itself, so the request was checked through fetch of the resolved href.

## Principles
All visual principles (view utilization, at first glance, compression, touch target, etc.): N/A, no markup, style or behavior change in the body.
- Touch target at exactly 768 px: non-blocking, owner deferred.
- Performance principle: script is a few synchronous lines; no measurable cost.

## Findings
1. (info) No visual change at 375/768/1440.
2. (info) The 404 on /api/state for an empty doc exists before this change.
