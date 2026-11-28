# 0016. Actions are a three-scope (template/group/doc) merge, server-owned

Status: Accepted

## Context

Certain comments are typed over and over verbatim across sections and docs
("Looks good.", "Done.") — a predefined action that posts fixed text as a
normal comment (rendered as a button in the UI) saves retyping, but needs a
sensible default set, the ability to customize per-group, and the ability to
override per-doc without affecting every other doc.

## Decision

An "action" is `{id, label, text}`: clicking its button posts `text` via the
exact same `/api/comment` path (and the same optimistic pending-echo, see
[0017](0017-optimistic-client-side-echo.md)) a hand-typed comment uses — no
parallel submission mechanism. Actions resolve via a three-level merge,
later scopes winning on id collision:

1. `DEFAULT_ACTIONS` hardcoded in `server.py` ("template" scope) — the
   single source of truth for defaults, not duplicated into `doc.html`.
2. That doc's group's `actions.json` ("group" scope, if the doc has a
   group).
3. That doc's own `actions.json` ("doc" scope).

`GET /api/actions?doc=<slug>` returns the merged list, each entry tagged with
which scope it came from (so the UI knows only a "doc"-scope entry is
promotable/clearly an override). `actions.json` at either scope is
server-owned, upserted only through `POST /api/actions`, exactly like
`listeners.json` — never hand-edited. `POST /api/actions/promote` copies a
doc-scoped action into its group's `actions.json`, additively (the doc keeps
its own copy too).

## Consequences

- Editing an inherited default (via the "✎ edit" link in `doc.html`) never
  mutates the shared template or group original — it always creates/updates
  a doc-scoped override with the same id, which the merge precedence prefers
  for that doc only. Other docs using the same id keep seeing the unedited
  version.
- "✎ edit" and "↑promote" diverge in visibility: edit is shown next to
  every action regardless of scope (template/group/doc all get the same
  edit-creates-a-doc-override behavior above), while promote is shown only
  next to doc-scoped actions, since only those exist in a form
  `/api/actions/promote` can copy into the group.
- The merge happens fresh on every `GET /api/actions` call (re-reading both
  JSON files and re-merging in Python) rather than being cached — simple,
  and cheap enough at this scale, but means every poll pays the cost of
  re-doing the merge even though actions rarely change.
- This is a second, independent "scoped config, server-owned, upsert by id"
  pattern alongside listeners — borderline duplication of concept (see the
  Borderline Calls note in the final report) that could in principle have
  reused a shared internal abstraction, but doesn't.
