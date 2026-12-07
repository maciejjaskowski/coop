# Code review, round 1: tell-user-when-slug-was-shortened (commit b49f51a)

Checked against `agents/REVIEW_CODE.md`.

- Comments in code: none added in `storage.py`, `routes_docs.py`, `index.html`, or the tests. PASS.
- Naming: `_full_slug`, `slug_is_shortened`, `slug_shortened`, `showSlugNotice` are clear. `_full_slug` is shared inside `storage.py` only (not read from another module), so the private-use guard is satisfied. PASS.
- Magic constants: the limit comes from `SLUG.max_length` (config.yaml / env). Tests name `OVERLONG_TITLE_LENGTH`, `NOTICE`, `NOTICE_TIMEOUT_MS`, `SETTLE_MS`. PASS.
- Message text is a literal in `index.html`. The page has no string table, so no change needed. PASS.
- Test file names: the UI test is named after the task, not after an ADR (`adr: none` in the task preamble). Accepted, as no ADR applies.
- `agents/coop-api.md`: in sync (field, truncation, dedupe note). PASS.
- `agents/architecture.md` implementation flags: not affected.
- `agents/prd.md`: not affected.

## Findings
1. `agents/ui-inventory.md` section 1.5 ("New doc / new group creation") says `createDoc` "on success calls `selectDoc()` + `load()`". It does not mention `#new-doc-notice` or `showSlugNotice`. Update section 1.5 (and the index.html element list, if one exists) so the doc matches the commit.
2. The notice element has no accessibility hooks. This is a code finding too: add `role="status"` to `#new-doc-notice` (see UI review finding 1).

Verdict: CHANGES REQUESTED
