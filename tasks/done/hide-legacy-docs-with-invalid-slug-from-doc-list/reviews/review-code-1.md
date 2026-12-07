# Code review, round 1 (commit a754aab)

- Comments: the diff adds none. The new test and code use clear names. OK.
- Magic constants: none added. The pattern is the shared `DOC_SLUG_PATTERN`, not a new literal. OK.
- Test file name: `test_0051_hide_legacy_docs_with_invalid_slug_from_doc_list.py` has ADR number 0051 and the task name; the task ADR is `0051-sanitize-rendered-markdown.md`. OK.
- Private cross-module use: `storage.DOC_SLUG_PATTERN` has no underscore, is public, and `routes_docs.py:321` already uses it. OK.
- ADR 0051 consistency: same family (hostile or legacy folder names must not reach the page). OK. `architecture.md` flags: no change needed.
- Minimal and focused: 2 lines in `list_docs`, order is right (before the archive-marker check).
- Finding 1 (docs, low): `agents/coop-api.md` is not in sync. It says `GET /api/docs?group=<group>` "returns every doc currently in the group" (line ~120) and says a bad slug gets 404 (line ~25), but does not say that `GET /api/docs` now omits folders whose name fails `[a-z0-9-]`. Add one sentence near line 25 or 120, for example: "`GET /api/docs` does not list a folder whose name is outside `[a-z0-9-]`, active or archived." Note: there is no `docs/coop-api` dir; the file is `agents/coop-api.md`.

Verdict: CHANGES REQUESTED
