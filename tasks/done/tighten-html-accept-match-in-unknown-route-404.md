---
adr: [adr/0051-sanitize-rendered-markdown.md]
findings: []
severity: low
---

# Tighten the HTML Accept match in the unknown-route 404

## Problem
Code review of `style-404-for-other-unknown-slug-routes` found three loose edges in `asset_not_found` (`routes_docs.py`):
- `/api` without a trailing slash is not matched as an API path, so it returns the HTML page instead of JSON.
- The `Accept` check is a case-sensitive substring test. `text/html;q=0` (HTML refused) returns HTML. `TEXT/HTML` returns JSON.
- No test covers a valid doc with a missing asset (`/<slug>/missing.png`).

## Scope
- Match the API prefix exactly (`/api` and `/api/...`), from one shared constant (`API_PATH_PREFIX` duplicates "api" in `RESERVED_SLUGS`).
- Parse `Accept`: compare media types case-insensitively and honour `q=0`.
- Add the missing test.

## Acceptance criteria
- [ ] `/api` and `/api/x` return JSON for every `Accept` header.
- [ ] `Accept: TEXT/HTML` returns the HTML page; `Accept: text/html;q=0` returns JSON.
- [ ] A valid doc with a missing asset returns the chosen 404 type for both `Accept` cases.
- [ ] The status code stays 404.

## Test plan
- Backend suite: one request per case above, assert status, content type and body.

## Implementation
- `asset_not_found` (`routes_docs.py`) now uses `is_api_path` (exact `api` or `api/` prefix, built from the shared `API_ROOT_SEGMENT`, also used by `RESERVED_SLUGS`) and `accepts_html` (splits `Accept` into ranges, compares media type case-insensitively, ignores ranges with `q=0`; an unparsable `q` counts as 1). Status stays 404.
- `agents/coop-api.md` updated.
- Tests in `tests/test_style_404_for_other_unknown_slug_routes.py`: `/api`, `/api/x` for four Accept values, `TEXT/HTML`, `text/html;q=0`, and a valid doc with a missing asset for both Accept cases. Four of them failed before the fix.
- Limits: no wildcard handling (`*/*`, `text/*` still give JSON), and no q-value comparison between ranges.

## Review
Round 1: feature reviewer APPROVED, code reviewer APPROVED. No UI review (backend only). Reports in `tasks/done/tighten-html-accept-match-in-unknown-route-404/reviews/`.
- Template version: not touched by this task (upgrade is at v87).
Non-blocking follow-ups (task `parametrize-accept-q-value-edge-cases-and-reject-nonfinite-q`):
- Parametrized test for `q`-value edge cases.
- Reject a non-finite `q` (`inf`).
- `*/*` and `text/*` are not handled (they still give JSON); known limitation from the task.
