---
ui_principle: Compression
adr: [adr/0050-history-search-and-version-diff.md]
findings: []
severity: medium
---

# Set the default history limit to 200 versions per target

## Problem
`history.max_entries` defaults to 0 (unlimited), so `state.json` grows without limit. The product owner decided on 2026-12-06: the default is 200 versions per target.

## Acceptance criteria
- [ ] `config.yaml` has `history.max_entries: 200`. The value 0 still means unlimited. The env override `INTERACTIVE_DOCS_HISTORY_MAX_ENTRIES` stays.
- [ ] ADR 0050 (status Proposed) text and Consequences are amended: default 200, decision date 2026-12-06. The "grows without limit by default" sentence is replaced.
- [ ] Existing entries beyond 200 are trimmed on the next write to that target (the next `PUT /api/section/html`), keeping the newest 200. Nothing is trimmed at start-up or on read. Say this in ADR 0050 and `agents/coop-api.md`.
- [ ] MOVED to history-trimmed-note (follow-up task, not done here). The UI shows when history was trimmed: the history view says that older versions were removed because of the limit, and the version numbering shown is stated clearly (version numbers are `index + 1` of the kept list; confirm in the ADR whether a trimmed-count is stored; if not, the UI says "older versions may have been removed" when the count is at the limit).
- [ ] `agents/architecture.md` (Configuration, history) and `agents/coop-api.md` ("History and search": it says history "only grows, unless ... above 0") match the new default.

## Test plan
- Backend: boundary tests at exactly 200 entries (nothing dropped) and 201 (oldest dropped, newest 200 kept, order kept); a target with 300 stored entries is cut to 200 on the next write and not before; `max_entries: 0` keeps all; the env override works; the default read from `config.yaml` is 200.
- UI: with a trimmed target, the history view shows the trimmed note; with a target below the limit it does not.

## Notes
- Code point: `rewrite_section_html` in `src/interactive_docs/storage.py`; existing tests in `tests/test_0050_history_and_version_search.py`.

## Implementation
- `config.yaml`: `history.max_entries` is now 200 (0 still means unlimited; env `INTERACTIVE_DOCS_HISTORY_MAX_ENTRIES` unchanged). No source change: `rewrite_section_html` already trims to the newest `max_entries` only on write, never at start-up or on read.
- ADR 0050, `agents/coop-api.md`, `agents/architecture.md` and `CONTEXT.md` already stated default 200 and trim-on-next-write on `upgrade`; checked, no edit needed. ADR 0050 says no trimmed-count is stored.
- Tests in `tests/test_0050_history_and_version_search.py`: default from `config.yaml` (env cleared); env override beats the default; 199 plus one write keeps all 200; 200 plus one write drops the oldest and keeps order; 300 stored entries are cut on the next write, not on read; `max_entries: 0` keeps all.
- Fail-without-fix: with the old `config.yaml` (0), 3 new tests fail; with the fix the full suite passes.
- Criterion 4 (UI trimmed note) moved to `history-trimmed-note`. Until it lands, the ADR 0050 Consequences sentence "The history view says when versions were removed" is not true.

## Review
Round 1: feature reviewer CHANGES REQUESTED (criterion 4, UI trimmed note, not implemented); code reviewer APPROVED with nits (nits fixed). The orchestrator split criterion 4 into the follow-up task `history-trimmed-note` (still queued in `tasks/prioritized.csv`). Round 2: feature reviewer APPROVED for the remaining scope (default 200, trim on next write). UI reviewer skipped (no UI files in the diff). Code round 2 not needed (nits only). Reports in `tasks/done/set-default-history-limit-200/reviews/`.
- Known gap: ADR 0050 line 24 ("The history view says when versions were removed") is not true until `history-trimmed-note` lands.
- Merged into `upgrade` with `--no-ff` (3298a1d). Backend after merge: 305 passed, 1 skipped.
