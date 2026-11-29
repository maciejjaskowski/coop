# 0043. Every comments.jsonl line carries a snapshot of the doc's current `shared_note.text`

Status: Accepted

Extends: [0036](0036-shared-note-agent-must-read.md)

## Context

[0036](0036-shared-note-agent-must-read.md) made `shared_note` a field the
agent must always read before reacting to anything in a doc, but gave it no
delivery mechanism of its own: the only way to see its current value is a
separate `GET /api/state` call, made on the agent's own discipline, every
time, before composing a reply. Nothing about the comment-notification path
itself (a live `tail -F` line, or a `GET /api/comments` catch-up entry, per
[0029](0029-comments-catchup-endpoint.md)) carries the note along, even
though the agent already has to fetch it on essentially the same cadence as
every comment it reacts to.

[0038](0038-live-template-serving-with-version-tagging.md)'s
`template_version` already establishes the shape for this: every line
appended to `comments.jsonl` -- a plain comment, a `tag_request` control
line, a `stop_listening` control line, a `task_done` control line -- is
tagged with a value read fresh at write time, not cached or copied in from
somewhere else. `shared_note` fits the same shape: read it fresh at the
moment a line is about to be written, and attach it to that line.

## Decision

A new helper, `storage._shared_note_snapshot(slug) -> str | None`, loads the
doc's `state.json` and returns `state.shared_note.text`, or `None` if the doc
doesn't load or has no `shared_note` set yet -- never an exception, since
every call site is best-effort tagging of a write that happens regardless of
whether this lookup succeeds.

Every call site in this codebase that appends a line to a doc's
`comments.jsonl` calls this helper and sets the result as that line's
`shared_note` field, same optional/omit-when-`None` convention
`template_version` already has:

- `POST /api/comment` (`routes_comments.py`) -- the main write path.
- `POST /api/tags`'s `tag_request` control line (`routes_comments.py`).
- `POST /api/listeners/clear`'s `stop_listening` control line
  (`groups.py`).
- `POST /api/tasks/{id}/complete`'s `task_done` control line (`tasks.py`).

`CommentLine` (models.py), `TagRequestLine`, `StopListeningLine`, and
`TaskDoneLine` all gain the same `shared_note: str | None = None` field.

The field is a plain JSON string, not a wrapped `<shared_note>...</shared_note>`
tag -- every other optional value already riding on these lines
(`template_version`, `new_item_title`, `parent_comment_id`, etc.) is a flat
JSON field, and nothing in this codebase wraps a value in an inline tag
anywhere, so a flat field is what's consistent here, not a new convention.

This snapshot is the note's *text* only (`shared_note.text`), not the whole
`SharedNote` object -- `updated_ts` is already visible to anyone who wants it
via `GET /api/state`, and the only thing a comment-reacting agent needs
inline is the text itself.

**`PUT /api/shared-note` itself still never writes a `comments.jsonl` line.**
[0036](0036-shared-note-agent-must-read.md)'s core invariant -- editing the
note triggers no notification -- is unchanged: this ADR only ever attaches a
snapshot to a line that some other write (a comment, a tag request, a
stop-listening signal, a task completion) was already going to produce.
Editing `shared_note` alone, with nothing else happening in the doc, still
produces zero lines and zero notifications.

`/api/comment/land`, `/api/reply`, `/api/section`, and `/api/item` are
unaffected: none of them write to `comments.jsonl` at all (per
[0028](0028-agent-reply-via-api-endpoint.md)/[0030](0030-agent-initiated-section-item-creation.md)/[0035](0035-comment-landing-via-api-endpoint.md),
they write `state.json` directly instead), so there is no line for this ADR
to tag on any of those paths.

The owner explicitly accepted that this means a `comments.jsonl` line now
always carries the full note text, even on the overwhelming majority of
writes where the note hasn't changed since the last line -- there is no
"only when it changed" diffing, matching `template_version`'s own
no-diffing precedent.

`SKILL.md`'s "Shared note" bullet is updated: the note snapshot riding along
on every comment notification is now the normal way an agent sees it, with
`GET /api/state` kept only as a fallback for before any comment has arrived
(e.g. the moment an agent starts watching a doc that already has a note).

## Consequences

- An agent reacting to any comment, tag request, stop-listening signal, or
  task completion already has that doc's current `shared_note.text` on the
  same notification, without a separate `GET /api/state` round trip --
  [0036](0036-shared-note-agent-must-read.md)'s "must always read it" rule is
  now satisfied by the data the agent already has in hand, not by a second
  call it has to remember to make every time.
- Every `comments.jsonl` line written through one of the four sites above
  carries the full note text, even when unchanged since the last line --
  accepted bandwidth cost, no attempt to diff or omit-when-unchanged.
- `GET /api/state` remains necessary for exactly one case: seeing the note
  before any comment has landed in a freshly (re)watched doc.
- `PUT /api/shared-note` is untouched and still writes no `comments.jsonl`
  line of its own -- this ADR adds a field to lines that already exist for
  other reasons, it does not create a new line or a new notification path.
- A future new comments.jsonl line type must decide whether to also carry
  `shared_note` -- the convention from this ADR onward is "yes, unless
  there's a specific reason not to", mirroring `template_version`'s
  already-universal coverage.
