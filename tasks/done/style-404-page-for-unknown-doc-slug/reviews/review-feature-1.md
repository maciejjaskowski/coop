# Feature review, round 1: style-404-page-for-unknown-doc-slug (commit bdac3e1)

Task: styled HTML 404 for unknown or invalid slug on `GET /<slug>/doc.html`; status stays 404; link to the doc list; JSON error stays for API routes.

## What I checked
- Backend suite: `.venv/bin/python -m pytest -q -p no:tach` -> 355 passed, 1 skipped.
- Probe with TestClient on a temp data dir (throwaway script in $TMPDIR):

| Request | Status | Content-Type |
|---|---|---|
| GET /nope/doc.html (unknown) | 404 | text/html, styled page |
| GET /Bad_Slug/doc.html (invalid) | 404 | text/html, styled page |
| GET /%3Cscript%3E/doc.html | 404 | text/html, page has no request data |
| HEAD /nope/doc.html | 405 | JSON (same for an existing doc: HEAD was never routed; not a regression) |
| GET /nope/, /nope, /nope/state.json, /nope/doc.html/, /nope/x/doc.html, /doc.html | 404 | JSON `{"error":"not found"}` |
| GET /api/state?doc=nope | 404 | JSON `{"error":"unknown doc",...}` |
| GET /_template/not-found.html | 200 | static page also reachable (harmless) |

- Mutation check on a `git archive` copy (new test file + `test_doc_html_template_copy.py`):

| Mutation | Result |
|---|---|
| status 404 -> 200 | killed (5 failed) |
| link href changed | killed (4 failed) |
| invalid-slug branch back to JSON | killed (3 failed) |
| unknown-slug branch back to JSON | killed (1 failed) |
| page appends the requested slug (reflection) | **SURVIVED (12 passed)** |

## Findings
1. (blocking) `test_requested_slug_is_not_reflected_in_page` is vacuous. The slug `<script>x</script>` contains `/`, so the request never matches `/{slug}/doc.html`. It falls into the catch-all and gets JSON. The mutation that reflects the slug into the page survives. Verified: a slash-free hostile slug (`/%3Cscript%3Ex/doc.html`) fails under the same mutation, so the test only needs a slug without `/`. The "no reflection" acceptance point (ADR 0051 safety) is therefore not protected by a test.
2. (non-blocking, follow-up task) Consistency: only `/<slug>/doc.html` gets the page. A browser that opens `/<slug>/` or `/<slug>` (typed by hand) still sees raw JSON. The task scope names only `/<slug>/doc.html`, so I do not block. The orchestrator can file a follow-up to send HTML 404 to any browser GET (Accept: text/html) outside `/api/`.
3. (non-blocking) Process: the commit deletes the task row from `tasks/prioritized.csv`. Plan says the orchestrator owns stage bookkeeping at merge. Orchestrator decides.

## Acceptance criteria
- Unknown slug shows page with link to `/`: met.
- Status stays 404: met.
- API keeps JSON: met.

Verdict: CHANGES REQUESTED
