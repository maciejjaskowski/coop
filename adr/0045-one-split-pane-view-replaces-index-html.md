# 0045. `index.html` is a split-pane view ("one"): a thread list on the left, an iframed `doc.html` on the right

Status: Accepted by human, Implemented

## Context

Opening a thread from `index.html` is a full page navigation to
`/{slug}/doc.html` ([0038](0038-live-template-serving-with-version-tagging.md)).
Checking several threads in a row means leaving the list each time and using
the browser's back button to return to it, re-fetching and re-rendering the
whole list on every round trip.

`index.html` also carried a "Group view" checkbox (localStorage `groupView`)
toggling between a flat list of doc cards and the grouped rendering
described in [0015](0015-groups-as-lightweight-event-stream.md). The flat
path is pure legacy: the grouped rendering serves every case the flat one
did, so the toggle only buys two code paths to maintain and one extra click
per session to reach the preferred rendering.

A grill-me session with the human settled on a split-pane layout as the
replacement shape, call sign "one".

## Decision

`index.html` is split into two panes:

- **Left pane** — narrower, collapsible. Shows the thread list clustered by
  group via `GET /api/groups` (most-recently-active group first — see
  [0015](0015-groups-as-lightweight-event-stream.md)), with no toggle: the
  flat/ungrouped rendering path and the "Group view" checkbox are removed,
  and grouped rendering is simply how the list renders. The list carries
  only active (non-archived) docs. A thread card's other behavior — unread
  dot, tag/work-status counts, listeners, archive — is unchanged from the
  pre-split rendering.
- **Right pane** — takes the rest of the screen, empty until a thread is
  selected. Clicking a thread in the left pane loads `/{slug}/doc.html` into
  an `<iframe>` in the right pane instead of navigating the top-level window
  away from `index.html`. The iframe reuses the existing per-doc page as-is
  (its own polling, comment/reply/tag logic per
  [0038](0038-live-template-serving-with-version-tagging.md)); no doc-viewer
  logic is duplicated into `index.html` itself.

Selecting a thread sets the browser URL's `?doc=<slug>` query parameter via
`history.pushState`, so the current selection is linkable and survives a
reload: `index.html` reads `?doc=` on load and pre-selects/loads that thread
into the right pane when present. The browser's native back/forward (via a
`popstate` listener) moves the selection the same way a full navigation
would. No separate in-app nav link is added for reaching this view, since
the existing "back to home" link from a doc page already returns here.

`archive.html` and the `GET /api/groups` mechanism itself are out of scope —
only `index.html`'s UI toggle and its flat-rendering code path are removed.

## Consequences

- Browsing multiple threads keeps the list visible and avoids re-fetching
  and re-rendering it on every selection.
- The right pane is a plain iframe: anything the embedded `doc.html` does
  with its own top-level URL (e.g. a future deep link to a specific section)
  is not reflected in `index.html`'s own address bar beyond `?doc=<slug>` —
  only the thread-level selection is addressable this way, not finer state
  inside the doc.
- There is exactly one rendering path for the thread list (grouped); a doc
  with no `group` still renders under a synthetic "No group" section, same
  as the grouped rendering always did.
- This records an experimental UI shape (call sign "one") for the hub's own
  landing page; it is not a decision about navigation structure beyond that
  page.
