# 0003. `version` is a single whole-document counter, not per-section

Status: Accepted

## Context

The browser's poll loop (see [0002](0002-poll-interval-instead-of-websockets.md))
needs *some* signal of whether anything changed, and d3's keyed join
(`render()` in `doc.html`) needs to avoid re-rendering sections that didn't
change, so an in-progress comment textarea elsewhere in the doc isn't wiped
out by a poll tick.

## Decision

`state.json` carries one top-level integer `version`, bumped by Claude Code
on every write (see [0004](0004-two-write-comment-reply-protocol.md) — it's bumped
twice per comment reaction). There is no per-section version or per-section
"last changed" timestamp. The browser doesn't even gate re-rendering on
`version` directly — `render()`'s d3 join instead compares a cache key
(`datumKey()`) per section against what it last rendered, so an unchanged
section's DOM is left untouched regardless of whether the doc-level `version`
moved.

## Consequences

- Simple to reason about and impossible to get out of sync: there's exactly
  one counter, bumped by exactly one writer (Claude Code).
- Every poll re-reads and re-diffs the doc's *entire* `sections` array
  client-side (via `datumKey()`), even if only one section changed — fine at
  the scale of one doc, explicitly called out in `SKILL.md`'s "Known
  limitations" as something to leave alone "unless a single doc grows to
  hundreds of sections."
- No section can be watched/polled independently of its parent doc — a
  listener (see [0011](0011-listener-registration-asymmetry.md)) always means "this
  whole doc," never "just this section."
