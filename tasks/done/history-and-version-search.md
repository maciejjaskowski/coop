---
ui_principle: No lost content
adr: [0009, 0043, 0010, 0050]
findings: [C-05, C-06, C-07, B-08]
severity: medium
---

# Thread history, diff between versions and search (user and agent)

## Problem
The user sees only section snapshots under "Previous versions (n)", and only when the agent made one. There is no whole-thread history, no diff between versions, and no search anywhere on the page. The agent can read each section's history in GET /api/state, but no endpoint or document tells it to search, and there is no per-version query. Old content is hard to find and to compare.

## Evidence
- C-05: tasks/review_ui/screenshots/c-history-open-1440.png
- C-06: tasks/review_ui/screenshots/c-history-open-1440.png
- C-07: no screenshot (API finding; see finding text in tasks/review_ui/findings.jsonl)
- B-08 (history part): tasks/review_ui/screenshots/b-history-1440.png

## Acceptance criteria
- [ ] The server snapshots a section automatically on every write that changes its html (not only when the agent asks).
- [ ] A history view lists versions with time and author; selecting two versions shows a diff.
- [ ] A thread search box searches current sections, history entries, comments and replies, and opens the matching item.
- [ ] A new endpoint (for example GET /api/history?doc=&q=) returns matches from history, comments and replies; it is documented in coop-api.md and in SKILL.md.
- [ ] Per-version query works: the agent can fetch one version of one section by id and index.
- [ ] Searching a 1,000-entry thread returns in under 200 ms.

## Test plan
- Backend (named after ADR 0009): automatic snapshot on write with real files in tmp dir; the history array only grows; search endpoint finds a word in a history entry, a comment and a reply.
- Backend: version of write bumps stays as in TESTING.md (+1 plain edit).
- UI suite: Playwright types a query, asserts a match from a previous version opens its details; opens the diff of two versions.

## Notes
- ADR 0009 says there is no versioning engine and no diff UI. This task contradicts it: amend ADR 0009 (or add a new ADR that supersedes the "no diffing UI" part).
- History in state.json grows without limit (ADR 0014 concern); decide retention with the product owner.
- Section ids stay the addressing scheme (ADR 0010).
- Shares the diff component with change-markers-and-reply-evidence.

## Implementation

What changed
- No new write path. Snapshots come from ADR 0048 (`PUT /api/section/html`, `storage.rewrite_section_html`, `DocTarget.history`, `HistoryEntry`). Only change to that format: optional `author` (the `agent_id` of the rewrite). Version number is derived: `index + 1`; the current html is the last version.
- New `src/interactive_docs/history.py`: `GET /api/history?doc=&q=` (sections, history, comments, replies), `?section_id=` (version list), `?section_id=&index=` (one version). It uses public `storage.doc_targets` and `storage.HISTORY`.
- UI (`_template/doc.html`, version 53): history list with version number, time and author, select two versions for a client-side word diff (`renderDiff`, reusable), thread search box (`/` focuses, Esc clears) that opens the matching item.
- `config.yaml` has a new `history:` section (`max_entries`, `search_max_matches`, `search_snippet_radius`); env `INTERACTIVE_DOCS_HISTORY_<KEY>`; `Config.history`.
- Proposed ADR `adr/0050-history-search-and-version-diff.md` (amends 0009); `agents/architecture.md`, `agents/coop-api.md`, `agents/ui-inventory.md`, `agents/prd.md`, `CONTEXT.md`, `SKILL.md` updated.

Decisions for the product owner
- Retention: unlimited by default (`history.max_entries: 0`).
- Search matches capped at 200; snippet radius 60 characters.
- Diff is word-level, computed in the browser.
- Agent direct edits of `state.json` get no snapshot; SKILL.md tells the agent to use `PUT /api/section/html`. The acceptance item "snapshot on every write that changes html" is met for the server write path (ADR 0048), not for direct file edits.

Verification
- `tests/test_0050_history_and_version_search.py`: snapshot with author, no author without agent_id, history only grows, +1 version bump, retention, search finds history/comment/reply, per-version query, 1,000 entries under 200 ms.
- `tests/ui/test_0050_history_search.py` (marker `ui`): search opens a previous version, comment and reply highlight, Esc clears, diff of two versions, diff escapes markup.
- Screenshots in `tasks/review/history-and-version-search/`: before-history.png, after-history-diff.png, after-search-results.png, after-search-opened.png.

## Review

- Feature reviewer: approved.
- Code reviewer: approved.
- UI reviewer: approved.
- Merge commit: 06c9c8e.

### Follow-ups

- A direct `state.json` edit credits the previous writer. Add a note in ADR 0050.
- The closing tag `</script >` is not matched by the pattern in `history.py`.
- The version preview shows literal backticks around "[script removed: ...]".
- ADR 0050 retention default is unlimited. The product owner must decide.
- Check that every user-initiated html write path takes a snapshot.
- `CONTEXT.md` has very long lines.
