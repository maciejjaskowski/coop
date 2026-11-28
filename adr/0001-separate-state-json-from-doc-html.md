# 0001. Separate `state.json` (Claude-owned) from `doc.html` (browser-owned)

Status: Accepted

## Context

The hub needs to let a human and a Claude Code session collaborate on the same
document without either side's writes corrupting the other's, and without
Claude having to run any code in the browser's process.

## Decision

Each doc's content is split into two files with opposite ownership and
opposite flow of information:

- `state.json` — the document's actual content (sections, comments, replies,
  tags, version). Written only by Claude Code (via direct file edits), read
  by the server (`GET /api/state?doc=<slug>`) and from there by the browser.
  The one exception is doc creation: `POST /api/docs`, triggered by the
  browser's "New thread" button, has `server.py`'s `_create_doc` write the
  initial `state.json` itself, before Claude Code ever touches the doc — a
  narrow, one-time carve-out for bootstrapping a new doc, not an ongoing
  second writer.
- `doc.html` — the rendering/UI code (d3 join, markdown/mermaid rendering,
  poll loop). Static once copied for a doc; Claude Code never edits it at
  runtime in normal situation. It normal situation it only ever reads `state.json` through the server's API.
  * the only situation when Claude Code is allowed to edit `doc.html` is when directly instructed by user to do so.

So `state.json` flows one direction (Claude → server → browser) and the
browser's own actions (comments, tag edits) flow the other direction, through
a different channel entirely (see [0006](0006-comments-jsonl-append-only-one-way.md)),
never by the browser writing `state.json` directly.

## Consequences

- Single-writer discipline per file means no file locking or merge logic is
  needed for `state.json` — only the server's `_write_lock`-protected
  `/api/comment` and `/api/tags` handlers in `server.py` ever append to
  `comments.jsonl` (in response to the browser's POST requests), and only
  Claude Code edits `state.json`.
- The browser can never corrupt document content, even if it's buggy or the
  user does something unexpected in devtools — the worst it can do is append
  a line to its own `comments.jsonl`.
- Restarting `server.py` loses nothing: it holds no state in memory, both
  files are the full source of truth on disk.
- The tradeoff is latency: a browser action is never reflected instantly in
  `state.json` — it has to wait for Claude Code to notice and react (see
  [0012](0012-tail-f-monitor-for-comment-watching.md) and
  [0004](0004-two-write-comment-reply-protocol.md)).
