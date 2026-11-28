# 0017. Optimistic (pending) echo for comments and tag edits

Status: Accepted

## Context

A submitted comment or tag edit doesn't appear in `state.json` until Claude
Code reacts to it (see [0004](0004-two-write-comment-reply-protocol.md)), which can
take much longer than one poll cycle. Showing nothing in the meantime would
make the page feel broken or unresponsive, as if the submission was lost.

## Decision

The browser renders its own just-submitted comment or tag edit immediately,
before the server confirms anything — an optimistic (pending) echo — using
the client-generated `id` it also sends in the POST body
(`crypto.randomUUID()`). `pendingComments[targetId]`
holds not-yet-confirmed comments (shown with an amber "sent, waiting to be
read" treatment via `bubble()`'s `isPending` styling); `pendingTags[sectionId]`
does the same for a tag save (amber "zapisywanie…" treatment via
`tagChipsOrPending()`). Each poll's `purgeConfirmedPending()`/
`purgeConfirmedTags()` drops the local placeholder once the real entry with
the matching client-supplied `id` shows up in `state.json` — `server.py`
honors a client-supplied comment `id` instead of generating its own
specifically to make this id-matching possible.

## Consequences

- The user's own input always appears instantly, regardless of poll timing
  or how long Claude Code takes to process it — the UI never looks like it
  silently dropped a submission.
- Adds client-side state (`pendingComments`, `pendingTags`) and a
  reconciliation step (purge-on-confirm) that has to be kept in sync with
  every new kind of browser-initiated write — e.g. actions reuse the same
  `postCommentText()` path and therefore get this for free, but any future
  browser-writable field would need its own pending/purge pair hand-built
  the same way, there's no generic "optimistic write" abstraction.
- If the server never actually processes the request (e.g. Claude Code never
  reacts, or the POST silently fails), the optimistic entry lingers
  indefinitely with no visible error — there's no timeout or retry/failure
  state shown to the user.
