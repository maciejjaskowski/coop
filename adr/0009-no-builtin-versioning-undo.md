# 0009. No built-in versioning/undo beyond comment/reply history

Status: Accepted

## Context

`state.json` is mutated directly and repeatedly by Claude Code (section
`html` overwritten, `tags` replaced, `replies` appended). An Owner who wants to
revert a change needs some way to get back to a previous state.

## Decision

The only built-in history is `history` entries that get snapshotted right
before a section/item's `.html` is overwritten (`{html, ts}` pairs, rendered
collapsed via `historyHtml()` in `doc.html`), plus the full `comments`/
`replies` thread itself. There is no undo button, no diffing UI beyond that,
and no automatic snapshotting of `state.json` as a whole (e.g. no git
versioning of the data directory, no backup-before-write). `comments.jsonl`
does note a human discovered `comments.jsonl.bak` existing in the data
directory (`~/interactive-docs-data/comments.jsonl.bak`), but this is not a
supported recovery mechanism — it's not written to by any code path in
`server.py`.

## Decision ctd.

To undo a change, the Owner asks for it in a plain-language comment, same as
any other change (e.g. "revert that last edit"), and Claude Code acts on it
like any other instruction, possibly consulting the section's own `history`
array.

## Consequences

- Minimal code: no versioning engine, no storage overhead beyond whatever a
  section's own `history` array accumulates (unbounded — see
  [0014](0014-json-files-as-storage.md) for the broader storage-growth tradeoff).
- "Undo" is informal and conversational — it relies entirely on Claude Code
  correctly interpreting an undo request and finding the right prior state
  in `history`, which is not guaranteed to exist for every kind of change
  (e.g. a `tags` change has no recorded history at all, only the current
  value).
- No protection against a destructive or wrong edit being made and no
  `history` entry existing to recover from it (e.g. the very first edit to a
  section, which has nothing to snapshot *from*).
