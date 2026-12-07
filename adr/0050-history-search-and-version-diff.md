# 0050. History search, per-version query and version diff

Status: Accepted (accepted by the product owner, 2026-12-06)

Amends: [0009](0009-no-builtin-versioning-undo.md) (the "no diffing UI" part). Builds on [0048](0048-section-html-rewrite-endpoint.md).

## Context

[0048](0048-section-html-rewrite-endpoint.md) snapshots a section's previous `html` into `history` on every `PUT /api/section/html`. The user still sees only a list of old html, cannot compare two versions, and cannot search. The agent cannot query one version. UI review findings C-05, C-06, C-07 and B-08 record this.

## Decision

- No new write path. `PUT /api/section/html` and `storage.rewrite_section_html` stay the only snapshot writers. A direct edit of `state.json` leaves no snapshot.
- The author of a version is the agent that wrote that `html`, not the agent that replaced it. A target stores `html_author` and `html_ts` (the `agent_id` and time of the last `PUT /api/section/html`); the snapshot copies them into the history entry as `{html, ts, author?}`. `ts` is the time the version was written; if `html_ts` is unknown (text that was never rewritten, for example the seed placeholder) `ts` is the time of the snapshot and `author` is absent. These fields are the only storage change to 0048; they are backward compatible. A version number is derived: `index + 1` for history entries; the current `html` is the last version, with `html_author` and `html_ts`.
- Search also covers comments in `comments.jsonl` that are not yet in `state.json` (sent, waiting to be read).
- A `<script>` in a version is never run in the history preview or diff. All three views (preview, diff, search snippet) show it as the text `[script removed: <code>]`.
- `GET /api/history` in `src/interactive_docs/history.py`: `?q=` searches current sections, history entries, comments and replies; `?section_id=` lists versions; `?section_id=&index=` returns one version. Ids address sections ([0010](0010-section-ids-as-addressing-scheme.md)).
- The browser shows a history view with time and author, a word diff between two versions computed client-side, and a thread search box that opens the matching item.
- New `history:` section in `config.yaml`: `max_entries` (default 200 versions per target; 0 = unlimited), `search_max_matches`, `search_snippet_radius`. Env `INTERACTIVE_DOCS_HISTORY_<KEY>`.
- Replaces the "no diffing UI beyond that" part of 0009. The rest of 0009 stays: no undo button, no whole-`state.json` versioning.

## Consequences

- `state.json` is bounded by default ([0014](0014-json-files-as-storage.md)): `history.max_entries` is 200 versions per target (decision of the product owner, 2026-12-06; it was 0, unlimited). Entries beyond the limit are removed on the next write to that target, oldest first; nothing is removed at start-up or on read. The history view says when versions were removed. `0` still means unlimited.
- Search scans every target in the doc on each request; fine for the 1,000-entry target of 200 ms.
- The diff component is reusable by other tasks.
