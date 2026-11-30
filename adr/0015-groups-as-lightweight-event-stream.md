# 0015. Groups are a lightweight label + event stream, not a query mechanism

Status: Accepted

## Context

An agent sometimes wants to watch a *group* of docs (e.g. every doc under
a "cloudai" initiative) without already knowing each doc's slug ahead of
time, and without needing to find out about a brand-new doc in that group
through chat.

## Decision

A "group" is just a free-form label a doc is optionally created with
(`state.json`'s top-level `group` field) — it changes nothing about how that
doc's own `comments.jsonl`/`state.json`/`listeners.json` work, each doc is
still watched individually exactly as in
[0012](0012-tail-f-monitor-for-comment-watching.md). What a group adds is a
*separate*, cheaper structural stream: `_groups/<group>/events.jsonl`, one
line per membership change (`new_doc` when a doc is created into the group,
`archived` when a member doc is archived — not on unarchive). Watching a
group means registering via `POST /api/listen-group` (same add-only
semantics as a doc listener), fetching current membership via
`GET /api/docs?group=<group>`, then tailing `events.jsonl` for what changes
after that — and still starting a normal per-doc watch for every member doc
found or announced. A group can also be created with zero docs in it yet
(`POST /api/groups`), so an empty group still shows up in the hub's thread
list, grouped like every other group, with its own "+ Add thread"
affordance.

## Consequences

- An agent can discover and start watching a brand-new doc the moment it's
  created into a group it already watches, without any chat message telling
  it the new doc's slug.
- Groups add no query capability over doc *content* — there's no way to ask
  "show me every doc in group X with an open question," only "list current
  membership" and "tell me about membership changes." Any content-level
  filtering is still a per-doc concern.
- A doc can belong to at most one group (`state.json`'s `group` field is a
  single value, not a list) — grouping is a single flat label, not a
  tagging/hierarchy system.
