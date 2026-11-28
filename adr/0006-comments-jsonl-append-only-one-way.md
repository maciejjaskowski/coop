# 0006. `comments.jsonl` is an append-only, one-way (browser→Claude) stream

Status: Accepted

## Context

The browser needs a way to tell a watching Claude Code session "something
happened here" (a comment, a tag change, a new section/sub-thread, a
listener being cleared) without being able to directly mutate `state.json`
(see [0001](0001-separate-state-json-from-doc-html.md)), and without Claude Code
needing to poll for that information itself.

## Decision

Every doc has its own `comments.jsonl`, a JSON-lines file that only ever
grows — lines are appended (`POST /api/comment`, and internally by
`/api/tags` and `/api/listeners/clear` as "control lines" like
`tag_request`/`stop_listening`), never edited or removed. It is strictly
one-way: the browser (via the server) writes it, Claude Code only reads it
(`tail -F`, see [0012](0012-tail-f-monitor-for-comment-watching.md)). There is no API
for Claude Code to write to `comments.jsonl`, and no API for the browser to
read arbitrary ranges of it (the browser only ever sees comments reflected
back through `state.json` once Claude Code has processed them).

## Consequences

- Simple consumption model: `tail -F` with `-n 0` to skip history is the
  entire read path, no offset-tracking or cursor needed.
- The file is a durable, ordered audit log of every request ever made on a
  doc, including ones Claude Code hasn't gotten to yet — nothing is lost if a
  watching session isn't running when a comment arrives, it's just picked up
  whenever a session next `tail`s from the start or resumes watching.
- Growing without bound: `comments.jsonl` is never compacted or rotated.
  Acceptable at the scale of a doc one person comments on; would need
  attention if a doc accumulated a very large comment history.
- Because it's one-way, there's no way for the browser to ask Claude Code a
  synchronous question and block on the answer — every interaction is
  fire-and-forget from the browser's side, reconciled later by polling
  `state.json`.
