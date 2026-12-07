# 0025. `src/` layout, `server.py` split into focused modules, `tach` enforces module boundaries

Status: Accepted

## Context

`server.py` is a single ~1235-line file holding, in order: app config
(`Config`, `_load_config`), slug/path helpers, every on-disk Pydantic model
([0021](0021-pydantic-schema-validation.md)) and every API request model,
doc-state computation helpers (tag/work-status counts, reply-id collection),
file I/O for both doc data and group data ([0015](0015-groups-as-lightweight-event-stream.md)),
the actions three-scope merge ([0016](0016-actions-three-scope-merge.md)),
and every FastAPI route handler ([0020](0020-fastapi-server.md)). Nothing
stops a route handler from reaching past the storage layer to read a file
directly, or a storage function from importing something route-specific —
there is no enforced separation between "parses/validates a shape," "reads
or writes a file," and "handles an HTTP request," only the order functions
happen to appear in the file. As the file grows, a flat module makes it easy
for a future edit to add exactly that kind of improper coupling without
anyone noticing until it's already load-bearing.

Splitting the file into modules by concern only prevents that kind of
coupling if something enforces the boundaries between the new modules —
otherwise it's the same flat-file problem, just renamed into several files
that are all still free to import each other however they like. A linter
that checks module-dependency direction only has something meaningful to
check once module boundaries actually exist. For that reason this ADR
treats the module split and adopting a boundary-enforcing tool as one
decision, not two: the split without enforcement would decay back to the
current state, and enforcement without a split has nothing to enforce.

## Decision

**Layout.** The codebase moves to a `src/` layout:
`src/interactive_docs/*.py`. `server.py` at the repo root is removed; its
contents are distributed into the modules below. `_template/`, `adr/`,
`agents/`, and per-doc data under `DATA_DIR` are unaffected — this ADR is
scoped to the Python package only.

**Module split.** `server.py`'s contents move into:

- `src/interactive_docs/models.py` — every schema this system validates
  against: the on-disk shapes ([0021](0021-pydantic-schema-validation.md))
  and every API request body, plus the per-entry-tolerant parsing that
  validates raw data against them without one bad entry failing the whole
  containing list (e.g. `CommentEntry`, `DocState`, `PostCommentRequest`,
  `_drop_invalid` today). A leaf module: nothing it needs lives anywhere
  else in this package.
- `src/interactive_docs/storage.py` — everything that reads or writes a
  doc's own on-disk files, independent of groups or HTTP: app
  configuration, slug/path resolution, the `state.json` read/write path
  (including the write lock), read-tracking, listener bookkeeping, and the
  doc-state computation helpers derived from a loaded doc (tag counts,
  work-status counts, reply-id collection) (e.g. `load_doc_state`,
  `save_read_ids`, `tag_counts` today).
- `src/interactive_docs/groups.py` — everything specific to groups: their
  own file layout, their own append-only event stream
  ([0015](0015-groups-as-lightweight-event-stream.md)), and the route
  handlers for listing/creating a group and for group-scoped
  listening/listener-clearing (e.g. `groups.append_group_event` today). Groups
  are a distinct enough concern (their own event stream, their own listener
  file) from per-doc storage to warrant their own module rather than
  folding into `storage.py`.
- `src/interactive_docs/routes_docs.py` — the route handlers for listing
  and creating docs, archiving a doc, fetching a doc's state, serving agent
  bootstrap instructions, and the static-page/asset routes (today's `/`,
  `/index.html`, `/archive`, `/archive.html`, and the catch-all doc-asset
  route).
- `src/interactive_docs/routes_comments.py` — the route handlers for
  posting a comment, listening to a doc, and setting tags (tagging queues a
  request the same way a comment does, per
  [0017](0017-optimistic-client-side-echo.md) — closer to the comment flow
  than to doc listing).
- `src/interactive_docs/routes_actions.py` — the actions three-scope merge
  logic ([0016](0016-actions-three-scope-merge.md)) and the route handlers
  for reading/setting an action and promoting one from doc to group scope.
  Kept together in one module rather than splitting merge-logic from
  routes: the merge logic is small, single-purpose, and not reused outside
  its own routes.
- `src/interactive_docs/app.py` — the FastAPI app instance, static file
  mounting, and wiring every router from the `routes_*`/`groups` modules
  together. This is what the ASGI server (e.g. `uvicorn`) points at.

Each `routes_*.py`/`groups.py` module exposes its handlers as a
`fastapi.APIRouter`, included into `app` from `app.py` — not decorated
directly against a shared global `app` imported from elsewhere, which would
make `app.py` a dependency of every route module instead of the other way
around.

**`tach` adoption and contracts.** [`tach`](https://github.com/gauge-sh/tach)
is added as a dev dependency and configured (`tach.toml`, or current
equivalent) to enforce the following per-module import rules, run as a
pre-commit check alongside the existing ones
([TESTING.md](../agents/TESTING.md)):

- `models.py` — depends on nothing else in this package (stdlib/`pydantic`
  only).
- `storage.py` — may depend on `models.py` only.
- `groups.py` — may depend on `models.py` and `storage.py` only.
- `routes_docs.py`, `routes_comments.py`, `routes_actions.py` — may each
  depend on `models.py`, `storage.py`, and `groups.py`, but **not on each
  other** (no `routes_docs.py` importing from `routes_comments.py`, etc.) —
  each route module is independently understandable without reading its
  siblings.
- `app.py` — may depend on all of the above. Nothing in this package may
  import `app.py` (it is the composition root, never a dependency).

This gives a strict layering: `models` ← `storage` ← `groups` ← `routes_*`
← `app`, enforced by `tach check` rather than left as a convention someone
has to remember while editing. A violation (e.g. `storage.py` importing a
`routes_*` module to reach a request model instead of using one from
`models.py`) fails the pre-commit check the same way a `pytest` failure
does.

**Out of scope.** This ADR does not change any endpoint's path, method,
request/response shape, or the FastAPI/Pydantic decisions themselves
([0020](0020-fastapi-server.md), [0021](0021-pydantic-schema-validation.md))
— it only reorganizes where the same code lives and adds enforcement that
it stays organized that way. Tests under `tests/` move/adjust their imports
to the new module paths but their behavior is unchanged.

## Consequences

- A route handler can no longer reach into another route module's internals
  without `tach check` failing — concerns stay separated by more than just
  "which section of the file happens to be nearby."
- `models.py` becomes verifiably side-effect-free and dependency-free within
  the package, which also makes it trivially reusable from a future script
  or test without pulling in FastAPI app wiring.
- Three new import boundaries (`storage`→`models`, `groups`→`storage`,
  `routes_*`→`groups`) must be kept in mind by anyone adding a feature that
  seems to need to skip a layer (e.g. a route needing something from
  `models.py` directly rather than through `storage.py` is fine; `storage.py`
  needing something from a `routes_*` module is not, and must be restructured
  instead, e.g. by moving the shared piece down into `models.py` or
  `storage.py`).
- A new dev-time dependency (`tach`) and a new pre-commit check are
  introduced; a contributor who skips `pip install -r requirements-dev.txt`
  (or equivalent) won't see the check run at all until they do, same
  general shape as the existing `pytest`/pre-commit dependency.
- Every import of `import server` or `from server import X` elsewhere in
  the codebase (tests, any future scripts) must be updated to import from
  the new `src/interactive_docs/*` module paths — a mechanical but
  repo-wide change.
