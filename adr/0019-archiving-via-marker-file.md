# 0019. Archiving is a marker file, not deletion or a move

Status: Accepted

## Context

A finished or abandoned doc thread clutters the hub's main landing page, but
it shouldn't be destroyed — its content and comment history remain useful,
and it should still be directly reachable if needed.

## Decision

`POST /api/docs/archive {doc, archived}` just creates (or removes) an empty
`<slug>/.archived` marker file next to that doc's `state.json`. Nothing about
`state.json`, `comments.jsonl`, or any other per-doc file changes —
archiving only changes whether `GET /api/docs` includes that doc by default
(filtered via `?archived=1` to see the archived set instead, which is what
`/archive` renders). The doc's own page (`<slug>/doc.html`) keeps working
identically whether archived or not — it can still be commented on and still
polls normally. Archiving a doc that belongs to a group also appends an
`archived` event to that group's `events.jsonl` (see
[0015](0015-groups-as-lightweight-event-stream.md)), the signal that tells a
group-watching session to stop tailing that one doc; unarchiving does not
re-announce it, since it was never un-announced in the first place.

## Consequences

- Archiving is instant, trivially reversible (delete the marker file, or hit
  "unarchive"), and loses no data — there's no separate "trash" or "cold
  storage" representation to migrate data into or out of.
- An "archived" doc isn't actually hidden from anyone who still has its
  direct URL or is still watching its `comments.jsonl` — it's purely a hub
  landing-page-list filter, not an access control or lifecycle state in any
  stronger sense.
- Because the per-doc files are untouched, archiving does nothing to reduce
  the ever-growing on-disk footprint called out in
  [0014](0014-json-files-as-storage.md) — it only changes what shows up in a
  listing.
