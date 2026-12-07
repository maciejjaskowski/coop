---
ui_principle: Safe rendering
adr: [adr/0051-sanitize-rendered-markdown.md]
findings: []
severity: low
---

# Handle an over-long slug on doc creation

## Problem
Follow-up from the UI review of `escape-doc-title-in-page-head`. A title whose slug is longer than the filename limit (about 255 characters) makes `POST /api/docs` return HTTP 500 (`OSError: File name too long`).

## Acceptance criteria
- [ ] The API returns a clean 400, or truncates the slug to a safe length, for an over-long title.
- [ ] No 500 for any title length.

## Test plan
- Backend suite: `POST /api/docs` with a 300-character title; assert status 400 (or a truncated slug) and that no file with an over-long name exists.

## Implementation
- Chose truncation (not 400). `storage.slugify` cuts the slug to `slug.max_length` (new `slug:` section in `config.yaml`, default 100, env `INTERACTIVE_DOCS_SLUG_MAX_LENGTH`), then strips trailing dashes. This covers doc, group and section slugs. The existing dedupe loop keeps truncated slugs unique.
- Docs: `agents/coop-api.md`. No UI or template change.
- Tests: `tests/test_overlong_slug.py` (4 tests; all fail without the change). Full backend suite: 312 passed, 1 skipped.
- Evidence (throwaway hub, port 8713, 330-character title):
  - Before: `POST /api/docs` -> `500 Internal Server Error`.
  - After: `POST /api/docs` -> `200 {"slug":"long-title-long-title-...-l"}` (100 characters).
- Open questions: none. Limitation: a dedupe suffix can make a slug a few characters longer than `max_length`.

### Rework 1
- Replaced the weak dash test with exact-slug tests (`"a"*99` and `"a"*100`). Verified in a temp copy: removing `.strip("-")` fails the first, removing the truncation fails both.
- Removed the stray `.gitkeep`.
- Added `slug` to the config section list in `agents/architecture.md`.
- `SlugConfig.max_length` is `Field(ge=1, le=200)`. An env value of 0, -1, 201 or 300 raises `ValidationError` at config load (tested).
- Follow-up task: `tasks/todo/tell-user-when-slug-was-shortened.md`.
