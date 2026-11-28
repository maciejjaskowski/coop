# 0013. `server.py` is stdlib-only, no framework or third-party dependencies

Status: Superseded by [0020](0020-fastapi-server.md)

## Context

The hub server needs routing, JSON handling, and static file serving — all
things a framework like Flask or FastAPI would make more ergonomic, at the
cost of a dependency and an install step.

## Decision

`server.py` imports only from the Python standard library (`json`, `os`,
`re`, `sys`, `threading`, `uuid`, `datetime`, `http.server`, `pathlib`,
`urllib.parse`). Routing is hand-written `if`/`elif` dispatch in `do_GET`/
`do_POST` on `SimpleHTTPRequestHandler`, and static file serving for
non-API paths falls through to `SimpleHTTPRequestHandler`'s own behavior
with a custom `directory` chosen per-request (`_select_static_root`).

## Consequences

- Zero install step — `python3 server.py` runs on any machine with a stock
  Python 3, no virtualenv or `pip install` needed before the hub works,
  which matters for a tool meant to be started quickly inside an agent
  session.
- No framework conveniences: request validation, routing table readability,
  and middleware (e.g. for auth, if that were ever added — see
  [0008](0008-no-auth-localhost-only.md)) are all hand-rolled and repeated per
  endpoint (each handler re-parses its own body and re-validates its own
  required fields).
- `CODE_DIR`/`_template/` being publishable with no dependency manifest to
  keep in sync (`requirements.txt`, lockfile) is a deliberate match for the
  stated goal of this half of the repo being open-sourceable as-is.
