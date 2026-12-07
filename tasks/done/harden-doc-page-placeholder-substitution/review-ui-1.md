# UI review 1: harden-doc-page-placeholder-substitution (HEAD 388648e)

Verdict: APPROVED (two low findings, no blockers)

Setup: throwaway hub on 127.0.0.1:8292, temp data dir, Chrome via Playwright at 1440 and 375, once with INTERACTIVE_DOCS_SENSITIVE default (on) and once with it set to 0. Hub 8161 not touched. Throwaway hub stopped by PID. Screenshots: `screenshots/review-ui-*.png`.

## Checks

| Check | 1440 | 375 | Evidence |
|---|---|---|---|
| Doc titled `{{SENSITIVE_MODE}} {{DOC_SLUG}} {{DOC_TITLE}} {{OUTBOX_CONFIG}} {{DRAFTS_CONFIG}} <b>x</b> & "q"`: literal text in tab title, h1, thread bar | pass | pass | review-ui-sens1-doc-tok-{1440,375}.png |
| Same doc: DOC_SLUG JS constant is the real slug (not the title) | pass | pass | evaluated in page |
| Same title literal in doc list (index) | pass | pass | review-ui-sens1-list-*.png |
| No page JS errors with token title | pass | pass | pageerror empty |
| Sensitive on: badge visible, `SENSITIVE_MODE` true | pass | pass | sens1 shots |
| Sensitive off: badge hidden, `SENSITIVE_MODE` false (also with the token title: not reinterpreted) | pass | pass | review-ui-sens0-*.png |
| Normal doc unchanged (title, bar, badge) | pass | pass | review-ui-sens1/sens0-doc-norm-*.png |
| Invalid slugs (`not a slug`, `BAD_Slug`, `nonexistent`, `{{DOC_SLUG}}`) give 404 | pass | pass | all 404 |

No layout regression. At 375 the long token title wraps in the head and truncates with an ellipsis in the sticky thread bar (existing behaviour).

## Findings (ranked)

1. LOW, No surprises: the 404 is a raw JSON body `{"error":"not found"}` (content-type application/json), shown as bare text in the browser (review-ui-404-*.png). It is not a styled page and does not say what to do next. This is the same shape the unknown-slug 404 had before the change, so it is not a regression. The new invalid-slug branch matches it. Optional follow-up: a small HTML 404 with a link back to the doc list.
2. LOW, No surprises: legacy doc folders whose slug does not match `[a-z0-9-]+` (I copied a doc dir to `Legacy_Doc`) still appear in the doc list and in `/api/docs`. Clicking one loads the index shell with the right pane showing the raw 404 JSON (review-ui-legacy-click-*.png). Before the change such a doc opened. Hub-created slugs always match the pattern (`slugify` only emits `[a-z0-9-]`), so this only affects hand-made or imported folders. Optional follow-up: have the doc list skip slugs that fail `DOC_SLUG_PATTERN`, or document the constraint.

## Notes
- Template untouched; user-visible effect is only: placeholder-like text in a title stays literal, invalid slugs 404.
- During the 375 sens0 run one Playwright navigation timed out once at 1440 (page load), and passed on rerun. Not related to the change.
