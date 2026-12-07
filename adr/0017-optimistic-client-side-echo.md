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

## Proposed amendment (status: Proposed, pending human acceptance)

A pending and a confirmed comment bubble are rendered by the same `bubble()`
path, so they differ only in the status label. For the owner's own comments,
single line breaks are kept (markdown `breaks` option). The time shows in the
browser's local time in short form ("14:32", "yesterday 14:32", "Mar 1
14:32"), in the language stored in `localStorage` under
`interactive-doc-lang` (fallback: the browser language; the key is confirmed by the owner 2026-12-06; the message catalog of [0054](0054-full-i18n-message-catalog.md) has the English fallback; the string moves follow in the i18n tasks); the full ISO value
is in the tooltip.

## Amendment (Proposed): offline outbox and honest send status

Status of this amendment: Proposed (for human acceptance). It adds a send
timeout, a retry and a visible failure state. A comment whose POST fails or
never returns no longer stays as a silent pending echo.

- Every pending comment has a send status: `sending`, `failed` or `sent`.
  The label "sent, waiting for the agent to read it" shows only for `sent`, that is, after
  `POST /api/comment` returned ok.
- Every comment that has not landed in `state.json` is stored in the **outbox**, a
  `localStorage` list per doc (key prefix from `config.yaml`, see below). The
  outbox survives reload and tab close, and is retried on load.
- A request is aborted after `outbox.request_timeout_ms`. A failed send is
  retried with exponential backoff (`retry_base_ms`, `retry_factor`, up to
  `retry_max_ms`), on a successful poll after an outage, and on the browser
  `online` event. A failed comment offers "retry now" and "copy text".
- A `sent` comment stays in the outbox until it lands in `state.json`. A
  reload shows it once, still as `sent`, and it is not posted again.
- A `sent` comment has a time limit (the amendment "No time limit for sent
  comments" below proposes to remove it): `outbox.sent_stale_after_ms`
  (default 900000, 15 minutes; proposed by the implementer, for the owner to
  confirm). The outbox entry stores the send time (`sentAt`, ms since epoch;
  an entry stored before this amendment uses its `ts`). After the limit the
  comment shows as stale ("sent, but not read by the agent yet",
  `data-send-status="stale"`) with two buttons: "retry" posts it again under
  the same `id` (idempotent, so no second comment) and "discard" removes it
  from the outbox. The text is kept until the user acts, nothing is posted
  without a click, and a reload keeps the stale state. A comment that lands
  before the limit is removed as before.
- The comment box is cleared only when the POST returned ok.
- A sticky offline banner shows while the hub is unreachable or a comment
  failed. Each failed comment is also marked on its own.
- `POST /api/comment` is idempotent on the client `id`: a second POST with an
  id already in `comments.jsonl` returns ok and appends nothing (ADR
  [0006](0006-comments-jsonl-append-only-one-way.md) stays true).
- The numbers live in the `outbox:` section of `config.yaml`. An env var
  `INTERACTIVE_DOCS_OUTBOX_<KEY>` overrides each key. `INTERACTIVE_DOCS_CONFIG`
  sets the path of the config file (default: `config.yaml` in the repo root).

## Amendment (Proposed): no time limit for sent comments

Status: Proposed, pending human acceptance. The owner decided 2026-12-06 to
remove the time limit that the amendment above added (template v81).

- A comment with Send status `sent` stays `sent` ("sent, waiting for the agent
  to read it") until it lands in `state.json`, however long that takes. There
  is no `stale` state, no label "sent, but not read by the agent yet", no
  `data-send-status="stale"` and no `outbox.sent_stale_after_ms` setting.
- The "retry" and "discard" buttons of the stale state are removed. The hub
  already stored the comment (the POST returned ok), so a retry could only be
  a no-op (the POST is idempotent on `id`) and "discard" would hide a stored
  comment from its author while it stays in `comments.jsonl`. No text can be
  lost, so no user-recoverable action is left to offer.
- The send time `sentAt` is no longer stored. An older stored entry that still
  has it is read as `sent` and the field is ignored. An old `config.yaml` that
  still has `sent_stale_after_ms` is ignored (the setting model has no such
  field).
- Every other Send status (`sending`, `failed`) and the retry behaviour of a
  failed comment ("retry now", "copy text", backoff) are unchanged.
