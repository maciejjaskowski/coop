# 0008. No authentication; binds to localhost only

Status: Accepted

## Context

The hub serves documents containing potentially sensitive work content
(design discussions, PRDs, internal decisions). It needs to decide whether to
support multiple users/machines or to stay scoped to a single person on a
single machine.

## Decision

`server.py`'s `ThreadingHTTPServer` is explicitly constructed with
`("127.0.0.1", PORT)` — it will not accept connections from any other host.
There is no login, token, API key, or any other access control anywhere in
the codebase; every `/api/*` endpoint is open to anything that can reach
`127.0.0.1:7010`. The module docstring states this plainly: "single-user
local tool, not a service."

## Consequences

- Zero auth code to write, maintain, or get wrong — appropriate for a tool
  one owner runs on their own machine.
- Must never be exposed beyond localhost (e.g. via a reverse proxy, SSH
  tunnel opened to others, or changing the bind address) without first
  adding real authentication — doing so would let anyone reach every doc's
  full read/write API with no restriction at all.
- Multiple people cannot collaborate on the same hub instance as distinct
  identities — "who commented" is only ever "the browser," there's no Owner
  identity concept at all, just one shared viewpoint.
