# 0020. `server.py` moves to FastAPI

Status: Accepted

Supersedes: [0013](0013-stdlib-only-server.md)

## Context

[0013](0013-stdlib-only-server.md) chose a stdlib-only `http.server` approach
for `server.py` specifically to avoid an install step and a dependency
manifest. The owner has since decided that tradeoff no longer holds: the
hand-rolled `if`/`elif` dispatch in `do_GET`/`do_POST`, and the per-endpoint
repetition of body parsing and required-field validation called out as a
consequence in 0013, has become more costly to maintain than a one-time
`pip install` is costly to pay. This is still the same process shape as
[0005](0005-single-shared-server-process.md): one server, one port
(`127.0.0.1:7010`), serving every doc as a `DATA_DIR` subfolder, single-user,
localhost-only (see [0008](0008-no-auth-localhost-only.md)) — nothing about
that is changing.

## Decision

`server.py` is rewritten on top of FastAPI (with Uvicorn as the ASGI server
it runs under). The existing endpoints (`/api/state`, `/api/docs`,
`/api/listen`, `/api/listeners/clear`, `/api/actions`, etc., as described in
`architecture.md`) keep their paths, methods, and JSON shapes — this is a
framework swap underneath the same API surface, not a redesign of the API
itself. Static file serving for `doc.html` and friends (currently
`SimpleHTTPRequestHandler` with a per-request `directory`, see
0007) moves to FastAPI's `StaticFiles`/
custom route equivalent. `requirements.txt` (or an equivalent dependency
manifest) is introduced to pin `fastapi` and `uvicorn`.

Request/response validation for each endpoint is handled via FastAPI's own
mechanism (Pydantic models — see [0021](0021-pydantic-schema-validation.md)
for how that extends to on-disk storage, not just request bodies).

## Consequences

- An install step (`pip install -r requirements.txt`, or equivalent via
  `uv`) is now required before `python3 server.py` (or
  `uvicorn server:app`) will run — this directly reverses the "zero install
  step" consequence of 0013, and the open-sourceability of `CODE_DIR`/
  `_template/` now depends on keeping that manifest in sync rather than on
  having no manifest at all.
- Per-endpoint request parsing and validation (previously hand-rolled per
  handler) is replaced by FastAPI's declarative routing and automatic
  request validation, removing the repetition 0013 called out as a cost of
  going stdlib-only.
- FastAPI's automatic OpenAPI docs (`/docs`) become available for free,
  useful for a single owner poking at the API directly, even though nothing
  in this project's workflow currently relies on it.
- The process, port, and single-shared-server model from
  [0005](0005-single-shared-server-process.md) are unchanged — this ADR only
  replaces what's inside `server.py`, not how it's run or how many of it run.
- This ADR records the decision; the actual migration of `server.py`'s code
  has not started as of this writing (see `prd.md`, "Key Technical
  Decisions").
