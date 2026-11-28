# 0002. Browser polls instead of using WebSockets/SSE

Status: Accepted

## Context

The browser page needs to pick up changes Claude Code makes to `state.json`
without the owner manually refreshing. A push mechanism (WebSocket, SSE) would
avoid the latency and wasted requests of polling, but `server.py` is
deliberately a plain stdlib `ThreadingHTTPServer` (see
[0013](0013-stdlib-only-server.md)) with no persistent per-client state.

## Decision

`doc.html` polls `GET /api/state?doc=<slug>` every `POLL_MS = 2500`
milliseconds (`setTimeout(poll, POLL_MS)` in the per-doc template), and
separately fetches `GET /api/actions?doc=<slug>` on the same cadence.
`index.html` and `archive.html` poll `GET /api/docs` on their own, slightly
longer 3000ms `setInterval` instead — the two page kinds don't share a single
poll interval. There is no WebSocket or SSE endpoint anywhere in `server.py`.

## Consequences

- Implementation stays trivial: no connection lifecycle, no reconnect logic,
  no server-side push machinery — a dropped connection self-heals on the next
  `setTimeout` tick, shown to the owner as "disconnected — retrying…".
- Worst-case latency for seeing a change is ~2.5s, acceptable for a document a
  single person is reading, not acceptable if this were ever a multi-user
  real-time tool.
- Every poll re-fetches the *whole* doc's `state.json`, not a diff — paired
  with the whole-doc `version` field (see
  [0003](0003-whole-doc-version-field.md)), this is cheap at the scale of one doc a
  human reads, but would not scale to very large documents or high comment
  volume without added infrastructure.
