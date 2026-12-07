# UI review 1: make-api-fetches-prefix-aware (agents/REVIEW_UI.md)

Verdict: APPROVED (1 nit)

Method: real Chrome (Playwright via `scripts/ui_review_env.sh python`), throwaway hubs on ephemeral ports (not 8123/8161), hub served bare and under Starlette `Mount` at `/hubprefix`, `/"><img src=x onerror=alert(1)>` and ``/a'b`c${1+1}``. Pages: landing `/`, `/archive.html`, `/<slug>/doc.html`; viewports 1440, 768, 375. Script: kept at `$TMPDIR/ui1.py` (not committed).

## Results
| Mount | Pages x widths | 4xx/5xx | Console errors | Dialogs / injected img | Links |
|---|---|---|---|---|---|
| none | 9 | doc page only: `404 /api/state` (fresh doc, pre-existing) | same single 404 | 0 / 0 | `/archive`, `/` ok, iframe `/review-doc/doc.html` |
| /hubprefix | 9 | doc page only: `/hubprefix/api/state` 404 (same as none) | same | 0 / 0 | `/hubprefix/archive`, `/hubprefix/`, iframe `/hubprefix/review-doc/doc.html`, instructions link `/hubprefix/api/instructions` |
| hostile | 9 | same | same | 0 / 0 | all stay in the encoded prefix |
| quote | 9 | same | same | 0 / 0 | all stay in the encoded prefix |

Landing lists the doc, archive lists the archived doc, a click on a thread opens its iframe, `escapeHtml` is a function on all pages, scripts load from `<prefix>/_template/...`.
Also: `tests/ui/test_favicon.py` 13 pass.

## Visual
Screenshots in `screenshots-ui1/` (`<mount>-<page>-<width>.png`, plus `<mount>-landing-thread-open-1440.png`). md5 of every no-prefix screenshot equals the prefix and hostile-prefix one for all 9 page x width combinations: no visual change from the prefix. Viewed: `prefix-landing-thread-open-1440.png` (list + open thread, normal layout), `hostile-archive-375.png` (archive, single column, no overflow).
Not compared: pixels versus the old (upgrade) pages; the change adds no markup or class, so no layout change is expected.

## Findings
1. (nit) The 404 on `/api/state` for a fresh doc is logged as a console error with or without prefix (pre-existing; the doc has no state yet). Worth a separate task if the "no console errors" bar should hold on new threads.
