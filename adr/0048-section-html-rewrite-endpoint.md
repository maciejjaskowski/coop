# 0048. `PUT /api/section/html` rewrites a section's `html` and snapshots the previous one into `history`

Status: Accepted, Implemented (accepted by the product owner, 2026-12-06)

Extends [0009](0009-no-builtin-versioning-undo.md) and [0030](0030-agent-initiated-section-item-creation.md).

## Context

[0030](0030-agent-initiated-section-item-creation.md) gave the agent an
endpoint to create a section or item, and [0028](0028-agent-reply-via-api-endpoint.md)
one to reply. Rewriting the `html` of an existing section still has no
endpoint: the agent edits `state.json` directly, bumps `version` by hand,
and snapshots the old `html` into `history` only if it remembers to
([0009](0009-no-builtin-versioning-undo.md)).

Keeping a "Decisions" section and an "Open questions" section current means
the agent rewrites the `html` of the same section many times in one thread.
A hand-made edit each time risks a lost snapshot, a missed version bump, or
a corrupted `state.json`.

## Decision

A new route, `PUT /api/section/html {doc, section_id, html, agent_id?}`, in
`routes_comments.py` next to `POST /api/section`.

- `section_id` is any section or item id in the doc, found by the same
  recursive walk as `POST /api/reply`.
- Under `storage.write_lock`: if the new `html` differs from the current
  one, and the current one is not empty, append `{html, ts}` of the current
  `html` to the node's `history` array; then set the new `html`, bump
  `version` by 1, write `state.json`.
- A new `html` equal to the current one is a no-op: no snapshot, no bump.
- `html` is required; an empty string is a valid replacement.
- The reserved shared-note section id is rejected with 400: the shared note
  lives in `shared_note`, not in a section's `html`, and keeps its own
  [0036](0036-shared-note-agent-must-read.md) / [0041](0041-shared-note-propose-sidecar-diff-review.md)
  flow, so this endpoint cannot bypass the diff review.
- 400 when `doc`, `section_id` or `html` is missing; 404 `unknown doc`;
  404 `unknown section_id`. Returns `{"ok": true}`.
- The call records its own metric like `POST /api/section`
  ([0031](0031-api-endpoints-record-metrics-synchronously.md)).

The `history` array only grows through this endpoint. It is the same array
and the same `{html, ts}` shape that `doc.html` already renders as
"Previous versions". This ADR adds no retention limit and no diff.

## Consequences

- Every agent rewrite of a section's `html` is snapshotted, so the user can
  always see the previous text.
- The "Editing an existing section's `html`" direct-file fallback is
  retired; `SKILL.md` and `agents/coop-api.md` point to this endpoint.
- Direct `state.json` edits of `html` still work but get no snapshot.
- `history` grows without limit in `state.json`
  ([0014](0014-json-files-as-storage.md)); retention stays an open question
  for the product owner.
