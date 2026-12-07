---
ui_principle: [No lost communication, Simple verification]
adr: [0028, 0047, 0009]
findings: [C-10, B-08]
severity: medium
---

# Change markers for rewritten sections and evidence in replies

## Problem
When the agent rewrites a section body, the page shows no marker and no diff, and the old text is hidden. The user cannot say what changed or where. Also, a reply has no source or evidence field, so the user cannot check an agent claim from inside the app.

## Evidence
- C-10: tasks/review_ui/screenshots/c-history-open-1440.png
- B-08 (evidence part): tasks/review_ui/screenshots/b-thread-full-1440.png

## Acceptance criteria
- [ ] A section with a changed body shows an "updated Xm ago" badge until the user views it.
- [ ] One click on the badge shows a diff of the new body against the previous version.
- [ ] The contents list shows the same marker for changed sections.
- [ ] A reply may carry an optional evidence list (link or section id plus a short quote). Without it, nothing changes in the display.
- [ ] Evidence links are clickable and open inside the app when they point to a section.
- [ ] SKILL.md asks the agent to attach evidence when it states a fact about code, data or another section.

## Test plan
- Backend (named after ADR 0028 and 0047): POST /api/reply with and without evidence; the schema validates (pydantic); old replies without the field still load.
- Backend: the badge data (changed-since-view) comes from the version or history entry; the version bump delta stays exact.
- UI suite: Playwright rewrites a section through the fake agent, asserts the badge and the diff; asserts the evidence link renders.

## Notes
- Follows the precedent of ADR 0047 (optional field on POST /api/reply). Needs an ADR amendment to ADR 0028 for the new field.
- Reuse the diff component from history-and-version-search.
- Related to ADR 0018 (read tracking on view): the badge should clear by the same rule; confirm with the product owner.

## Implementation
- Two commits on branch `task/change-markers-and-reply-evidence`: backend first, UI second. Template version 59. New ADR [0055](../../adr/0055-reply-evidence-and-change-markers.md), status Proposed (amends 0028; follows 0047).
- Backend: `POST /api/reply` takes optional `evidence` (`[{url?, section_id?, quote?}]`, each item needs `url` or `section_id`, else 400). Stored on the reply entry; absent for a reply without it (`exclude_none`). Old replies still load; an invalid stored item is dropped, not the reply. The marker data already exists: `html_ts` and the last `history` entry from `PUT /api/section/html`; the version delta stays +1 per write (tested). `SKILL.md` step 7 and `agents/coop-api.md` ask for evidence.
- UI: `.change-marker` button ("updated Xm ago", at least 24 px) in the section title bar and `.toc-change-marker` chip in the contents list. One click (or Enter) opens a collapsed section, shows the word diff from the previous version (`renderDiff`, reused) with a "Close changes" button, stores `html_ts` as viewed and moves focus to the close button. Viewed state: `localStorage` key `interactive-doc-change-viewed:<slug>`, map of target id to `html_ts`; shape is validated (a missing or wrong-shaped value counts as a first visit and baselines every section; non-string values are ignored). Tab sections show the newest changed pane. Age text ticks every 30 s.
- Evidence rendering: `evidenceHtml()` under an agent reply. `http(s)` links open in a new tab with `noopener noreferrer`; other schemes and unknown section ids are inert text; a section id link opens that section (or tab pane) in the app. Folding a reply hides evidence. No colour literals outside CSS custom properties (`--change-marker-*`, `--change-diff-*`, `--evidence-*`).
- Docs: CONTEXT.md (Evidence, Change marker), `agents/prd.md` 4.2.4, `agents/ui-inventory.md` 5 and 7, `agents/architecture.md` item 53, `agents/coop-api.md`.
- Tests: `tests/test_0055_reply_evidence.py` (12), `tests/ui/test_0055_change_markers_and_reply_evidence.py` (22). Both proven to fail without the change (backend 7 failures; UI 3 sampled tests fail against the old template).
- Screenshots: `tasks/done/change-markers-and-reply-evidence/` (`marker-*`, `diff-and-evidence-*` at 1440, 1280, 768, 375; `marker-keyboard-focus-1440.png`).
- Round 1 rework: the contents dropdown (`#toc-select`, below xl) appends " (updated)" to a changed section; the word diff keeps a space at block boundaries; the diff header wraps; inert evidence text uses #475569 (AA contrast); the contents chip font is 0.6875rem (11 px; kept small so it fits the contents row).

### Known limitations
- The evidence list has no size cap.
- `html_ts` has one-second resolution, so two rewrites in the same second after a view do not bring the marker back.
- The first body written into an empty section creates no history, so it has no marker and no diff.
- The open state of the diff is kept in memory only; after a reload the marker is gone and the diff cannot be reopened from the page (the history panel still works).

### Open questions for the product owner
1. When does the marker clear? Implemented: only when the user opens the diff (ADR 0018's clear-on-poll would remove it before the user sees it). Alternative: also clear when the section scrolls into view.
2. First visit in a browser takes every existing rewrite as viewed (no marker flood). A user who opens a doc for the first time after many rewrites sees no markers.
3. The viewed state is per browser, not on the hub.
4. Evidence list has no size cap and no `kind` per item (link or section is inferred from the field).

## Review
Three rounds, three reviewers each (feature, code, UI). Final outcome: all APPROVED in round 3. Reports: `tasks/done/change-markers-and-reply-evidence/reviews/` (only the reports on disk at merge time are kept: feature r1, code r1, UI r1-r3; the feature and code reports of rounds 2 and 3 were not saved). Review screenshots: `reviews/review-ui-screenshots-{1,2,3}/`.
- Round 1: feature APPROVED; code CHANGES (10 minor); UI CHANGES (4 findings + a note). Fixed: dropdown suffix " (updated)", diff paragraph spacing, diff header wrap, AA contrast of inert evidence text, and the code findings.
- Round 2: feature APPROVED; code CHANGES (5 minor); UI CHANGES (1: "Close changes" clipped at 375 px; root cause the shell wrapper `.columns > div.overflow-x-auto`). Fixed.
- Round 3: feature, code and UI APPROVED. The round-2 layout fix (column min-width floor `min(<floor>, 100%)`) is part of the implementation, not a separate change.
- Merged into `upgrade` without conflicts. Backend 297 passed, 1 skipped; UI file 27 passed. ADR 0055 stays Proposed.
- Follow-ups: `name-column-max-width-literal`, `decide-change-marker-and-evidence-limits`, `reprove-round-1-ui-tests-on-final-commit`.
