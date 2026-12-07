# Code review 1: mark-0052-thread-switch-amendment-proposed-in-adr-header-and-architecture

Commit ae7fe8c. Verdict: APPROVED. Docs only, no code changed.

Checks (agents/REVIEW_CODE.md):
- Comments in code / magic constants: N/A (no code).
- agents/coop-api.md and architecture.md implementation flags: no code change, so still in sync. Entry 52 keeps "Accepted, Implemented" and adds the Proposed note.
- Test file names match ADR number: tests/ui/test_0052_* exist; unchanged.
- ADR stays Proposed only for the amendment: header and the Thread switch bullet (already labelled Proposed) agree. The base ADR keeps its accepted status.
- No human acceptance claimed for the amendment: confirmed. The existing "accepted by the product owner" refers to the base ADR and the sensitive-mode amendment.
- Commit completeness: 3 files (2 modified, 1 rename). No stray files; worktree clean.

## Blocking findings
None.

## Non-blocking findings
1. Header sentence "Accepted, Implemented ... including the sensitive-mode amendment. The Thread switch amendment ... is Proposed" is acceptable but a reader may read "Accepted, Implemented" as covering the whole ADR. Consider "Accepted, Implemented, except the Thread switch amendment (Proposed)".
2. architecture.md entry 52 comma splice (see feature review finding 3).
3. Task file ACs unchecked and test evidence not recorded.
