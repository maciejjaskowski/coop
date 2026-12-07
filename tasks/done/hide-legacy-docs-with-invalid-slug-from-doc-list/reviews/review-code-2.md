# Code review round 2: hide-legacy-docs-with-invalid-slug-from-doc-list

Reviewer: orchestrator (narrow re-check of a one-line docs rework, commit be1c265).

Round 1 finding: `agents/coop-api.md` did not say that `GET /api/docs` omits folders with an invalid slug.

Check: `git show be1c265` changes only `agents/coop-api.md`, +1 line:
"`GET /api/docs` omits folders whose name fails the slug pattern `[a-z0-9-]`, active and archived."
This matches the finding. No code change, no comment, no constant.

Verdict: APPROVED
