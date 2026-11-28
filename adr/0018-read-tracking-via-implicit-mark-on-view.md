# 0018. Read/unread tracking is implicit — viewing a doc marks it read

Status: Accepted

## Context

The hub landing page wants to show which docs have a reply the user hasn't
seen yet, and a doc page wants to highlight a reply as "new" exactly once.
This needs some notion of "read," without adding a login/identity system
(see [0008](0008-no-auth-localhost-only.md)) for a per-user read state to attach to.

## Decision

There is no explicit "mark as read" endpoint or button anywhere. Instead,
every `GET /api/state?doc=<slug>` call — which is just the page's normal
2.5s poll, not a special action — does double duty: it computes
`_unread_reply_ids` (every reply id not yet in `<slug>/read_state.json`) and
returns it once in the response for the page to show a one-time "NEW" badge
on, and it immediately writes every reply id currently in the doc into
`read_state.json` as read, server-side, synchronously in that same request.
`GET /api/docs`'s `has_unread` boolean (shown as a red dot on the landing
page) is computed the same way, from the same `read_state.json`.

## Consequences

- Zero UI needed for read-tracking — simply opening/polling a doc page is
  sufficient, which matches how a single person actually uses the tool (if
  you're looking at it, you've read it).
- "Read" is a single, shared state per doc with no concept of *who* read it —
  fine for one user, meaningless if a second person or session polls the
  same doc (their poll would mark things read without them necessarily
  having looked yet).
- The "NEW" badge is reported exactly once per reply, by design — reloading
  the page a second time after that first poll shows no "NEW" badge even if
  the user genuinely missed it, since `read_state.json` was already updated
  on the first poll that saw it.
- Only `replies` (each needing an `id` — see
  [0010](0010-section-ids-as-addressing-scheme.md) for the parallel id discipline)
  are tracked this way; a silent `html` edit with no accompanying reply has
  no id of its own and is invisible to this mechanism entirely.
