# 0041. The agent proposes a new `shared_note` via a sidecar file the user reviews as a diff, instead of writing `state.json` directly

Status: Accepted

## Context

[0036](0036-shared-note-agent-must-read.md) made `shared_note` a doc-wide
field the agent must always *read*, but established it as strictly
browser-edited on the *write* side: the only mutation path, `PUT
/api/shared-note`, is meant for the human user and silently overwrites
`state.shared_note` (bumping `version`, never writing a `comments.jsonl`
line).

The owner wants the agent itself (Claude Code) to be able to *suggest* a new
`shared_note` text — for example, after a long session, proposing an updated
standing summary for the next session to read. The agent silently
overwriting the user's own note, the same way `PUT /api/shared-note` does
for the user, was explicitly rejected: the user wants to see a diff of the
agent's proposed text against the
current text and decide whether to keep it, edit it, or ignore it — the same
review posture as a pull request, not a direct commit.

Two low-complexity designs were discussed and rejected before this one:

- A dedicated "approve"/"reject" endpoint pair. Rejected — unnecessary
  complexity; the existing `PUT /api/shared-note` already lets the user make
  the proposed text (or any edited version of it) permanent by saving, so a
  separate "approve" step would just duplicate that save.
- Auto-expiring a stale, never-reviewed proposal. Rejected — the user is
  fine with a proposal sitting unreviewed indefinitely; there is no
  notification pressure to act on it (consistent with ADR 0036's silent
  spirit), so a TTL would only add complexity without a matching need.

## Decision

A new sidecar file, `<slug>/shared_note_proposal.json`, holds at most one
pending proposal per doc: `{"text": "...", "proposed_ts": "..."}`. It is
**never** merged into `DocState`/`state.json` — `DocState` (models.py) gains
no new field for it, so it can never accidentally round-trip through
`storage._load_doc_state`/`_write_doc_state` the way a real `state.json`
field would.

`POST /api/shared-note/propose` (routes_comments.py, alongside `PUT
/api/shared-note`) takes `{doc, text}`:

- 400 `{"error": "shared-note/propose needs doc"}` if `doc` is missing.
- 404 `{"error": "unknown doc"}` if the doc's `state.json` doesn't load.
- Otherwise, under `storage._write_lock`, writes/overwrites the sidecar file
  via `storage._write_shared_note_proposal(doc, text, now)`. **Last proposal
  wins** — a second call simply replaces the file, no queueing, no locking
  beyond the existing `_write_lock`, since only one proposal can be pending
  per doc. Returns `{"ok": True}`.
- Deliberately does **not** touch `state.json` (no `version` bump) and does
  **not** write a `comments.jsonl` line — same silent-by-design spirit as
  ADR 0036's `PUT /api/shared-note`, except here the agent is the actor the
  endpoint stays invisible to the *user's* notification stream for, not vice
  versa: the user is meant to discover a pending proposal visually, on their
  own doc page, not via a comment/tail-F event.

`GET /api/state` (routes_docs.py) reads the sidecar fresh on every request
via `storage._load_shared_note_proposal(doc)` and, if present, attaches it to
the JSON response as `pending_shared_note_proposal` (omitted entirely when no
sidecar exists — same "absent, not null" convention `shared_note` itself
already uses when a doc has none). This is a **derived, transient** field,
computed the same way `tag_counts`/`work_status_counts`/`listeners` already
are in that handler (attached to the `dict` after `state.model_dump()`, never
part of the pydantic model that gets serialized back to disk).

`PUT /api/shared-note` (the existing ADR 0036 endpoint) gains one addition:
after it successfully writes `state.json`, it calls
`storage._delete_shared_note_proposal(doc)` — a `Path.unlink(missing_ok=True)`
no-op if there was never a pending proposal. Every save resolves whatever was
pending, regardless of whether the saved text matches the proposal verbatim:
the user may have copy-edited the agent's suggestion before saving, or
ignored it and written something unrelated — either way, a stale proposal
should never keep appearing as a diff target against text the user already
acted on.

No `POST /api/shared-note/propose/reject` or `.../approve` endpoint exists,
and none is planned — explicitly rejected per Context above. No expiry job
or TTL on the sidecar either — a proposal may sit unreviewed indefinitely.

## Consequences

- The agent gains a way to suggest a `shared_note` update without ever
  risking a silent overwrite of the user's own text — the user always sees
  the proposal as a diff before it can take effect, and effecting it is just
  an ordinary `PUT /api/shared-note` save, no new "apply" mechanism.
- `shared_note_proposal.json` is a second sidecar file alongside
  `notes.json` (ADR 0034) that lives outside `DocState`'s schema entirely —
  unlike `notes.json`, its invisibility requirement runs the opposite
  direction (the *user* must see it, not the agent avoiding it), so it needs
  no `tach` boundary or AST test, only the ordinary read-on-GET/delete-on-PUT
  wiring described above.
- `GET /api/state`'s response shape gains one more derived, optional key,
  the same way `tag_counts`/`work_status_counts`/`listeners` already are —
  no migration needed for docs that predate this ADR, since a missing
  sidecar file simply omits the key.
- "Last proposal wins" means a second `propose` call before the first is
  reviewed silently discards the first — accepted as fine per Context above,
  since there is exactly one reviewer (the doc's user) and no cross-agent
  coordination requirement.
