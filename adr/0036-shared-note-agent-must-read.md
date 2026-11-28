# 0036. A doc's `shared_note` is the structural inverse of `notes.json`: the agent must always read it, but is never notified when it changes

Status: Accepted

## Context

[0034](0034-notes-json-agent-invisible.md) gave a doc's user a place to write
notes the agent must never read: `notes.json`, a sibling file the agent is
instructed to never open, with that invisibility enforced structurally
(separate file, `tach` boundary, single importer, three layers of tests).

The owner identified the opposite need: a single, doc-wide note the agent is
*required* to read before replying to anything in that doc, functioning like
`CLAUDE.md` but scoped to one document — a standing reminder/context the user
edits directly, not a comment the agent has to notice and act on. The two
features share one property (the agent is never notified when the user edits
either) but are inverses on the other axis: `notes.json` the agent must never
read; `shared_note` the agent must always read.

Because the agent must always read it, `shared_note` does not need
`notes.json`'s structural invisibility machinery — it lives as an ordinary
field on `state.json` itself, which the agent already reads in full when
reacting to any comment in that doc (see [0004](0004-two-write-comment-reply-protocol.md)).
No new file, no `tach` boundary, no AST test is needed for *visibility*; what
this ADR does need to guarantee is the opposite property: that editing it
never looks like a normal content change requiring the agent's attention.
Today, a normal comment arrives via a `comments.jsonl` line that `tail -F`
streams to the agent in real time (per [0001](0001-separate-state-json-from-doc-html.md)/[0004](0004-two-write-comment-reply-protocol.md)).
An edit to `shared_note` must never produce such a line — the whole point is
that the user can update their standing reminder without triggering a
reaction, the same way editing `CLAUDE.md` doesn't itself prompt a reply.

The existing top-level section `notatka-wspolna` (created ad hoc via the
browser's "+ Add a new section" control, during the design conversation that
produced this ADR) is repurposed as the UI location for this field — it
stops being a normal comment-thread section once the frontend work lands,
leaving just its `id`/`title` for the browser to anchor the editor to.

## Decision

`DocState` (models.py) gains an optional top-level field,
`shared_note: SharedNote | None`, where `SharedNote` is `{text: str,
updated_ts: str | None}` — absent/`None` by default, same as a doc with no
notes.json yet.

A new route, `PUT /api/shared-note`, lives in `routes_comments.py` alongside
`/api/comment`/`/api/reply`. It takes `{doc, text}`:

- 400 `{"error": "shared-note needs doc"}` if `doc` is missing. `text` may be
  an empty string (clearing the note) but the key itself, like `doc`, must
  be present — `None` is treated the same as `""`.
- 404 `{"error": "unknown doc"}` if the doc's `state.json` doesn't load.
- Otherwise, under `storage._write_lock`: set `state.shared_note =
  SharedNote(text=text, updated_ts=now)`, bump the doc's top-level `version`
  by 1, write `state.json` back. Returns `{"ok": True}`.

Critically, **this endpoint never writes a line to `comments.jsonl`** — it
only writes `state.json` directly, the same shape `/api/awaiting/clear`
([0033](0033-awaiting-user-input-field.md)) already uses for a
browser-initiated `state.json` write with no agent notification. `version`
*is* bumped (so the browser's own `GET /api/state` poll picks up the saved
text), but bumping `version` with no corresponding `comments.jsonl` line is
exactly what makes this invisible to the agent at write time: the agent has
no `tail -F`/`GET /api/comments` mechanism that watches `version`, only
`comments.jsonl` — only a human reading the raw diff of `state.json` would
notice `shared_note.updated_ts` changed.

`SKILL.md` gains a new rule, analogous to how `CLAUDE.md` works but scoped to
one document: before composing any `POST /api/reply` call for a doc that has
a non-empty `shared_note.text`, the agent reads that field's current value
(e.g. `jq '.shared_note' <doc>/state.json`, consistent with the SKILL.md
`jq`-over-full-`Read` convention established alongside this feature) and
treats it as mandatory context before drafting the reply. This is an
explicit carve-out against the just-adopted "read only the one relevant
section via `jq` when deciding how to react" habit — `shared_note` is the
one field that must be checked regardless of which section a comment landed
in, since it's document-wide, not section-scoped.

### Extension: every new doc gets the anchor section from the start

The repurposed `notatka-wspolna` section referenced in Context above only
existed because it happened to be created ad hoc, through the browser's
generic "+ Add a new section" control, during the design conversation. The
user decided against a self-serve "+ Add shared note" button to backfill it
per-doc; instead, `routes_docs.py`'s `create_doc` (`POST /api/docs`) now
appends `{id: storage.SHARED_NOTE_SECTION_ID, title:
storage.SHARED_NOTE_SECTION_TITLE, html: ""}` as a third default section,
alongside `general`/`artifacts`, for every doc from the moment it's created.
`SHARED_NOTE_SECTION_ID`/`_TITLE` live in `storage.py` (`"notatka-wspolna"` /
`"Notatka wspólna"`) as the single source of truth both `routes_docs.py` and
`routes_comments.py` read from — neither module may depend on the other
(ADR 0025's module boundaries), so the reserved id/title can't live in just
one of them without duplicating it.

### Extension: `POST /api/shared-note/section` as a backfill path

Docs created before the extension above still have no `notatka-wspolna`
section. Creating it through the existing agent-initiated `POST /api/section`
(ADR 0030) does not work: that endpoint slugifies an arbitrary `title`
through `storage._slugify`, and `storage._slugify("Notatka wspólna")` does
not produce the exact reserved id `notatka-wspolna` the frontend's
`sectionHtml()` keys off (Polish diacritics are stripped rather than
transliterated — a separate, pre-existing `_slugify` limitation, not
something this ADR fixes). `/api/section` is also documented as
agent-initiated only, not a browser-facing creation path.

`POST /api/shared-note/section {doc}` remains available as a manual backfill
endpoint for exactly this case — it is no longer needed by new docs, but
existing older docs can still be brought up to date with it:

- 400 `{"error": "shared-note/section needs doc"}` if `doc` is missing.
- 404 `{"error": "unknown doc"}` if the doc's `state.json` doesn't load.
- If a section with id `notatka-wspolna` already exists anywhere in the doc
  (found via `storage._find_target`, same recursive lookup `/api/reply`
  uses), return `{"ok": True}` without writing anything — **idempotent**,
  safe to call on every page load.
- Otherwise append `{id: "notatka-wspolna", title: "Notatka wspólna", html:
  ""}` to the doc's top-level `sections`, bump `version` by 1, write
  `state.json`. Returns `{"ok": True}`.

No `agent_id` parameter and no call to `storage._record_api_reply_metric` —
unlike `/api/section`, this isn't an agent-authored write, it's the browser
ensuring its own anchor point exists, the same family as `/api/notes` and
`/api/awaiting/clear`.

## Consequences

- A doc can carry one standing, document-wide reminder the user maintains
  without ever writing a comment or triggering a notification — editing it
  costs the user nothing in agent attention, the same way editing
  `CLAUDE.md` doesn't itself prompt Claude Code to do anything.
- `shared_note` needs none of `notes.json`'s structural-invisibility
  machinery (no new file, no `tach` boundary, no AST test) because its
  requirement runs the opposite direction: the agent must read it, not avoid
  it. Its only enforcement need — never triggering a notification on write —
  is met by simply never writing to `comments.jsonl`, the same no-notify
  shape `/api/awaiting/clear` already has.
- The agent now has a once-per-reply checklist item (read `shared_note`
  before replying to anything in a doc that has one) that isn't satisfied
  automatically by the `jq`-single-section habit just adopted for deciding
  how to react — this has to be called out explicitly in `SKILL.md`, or the
  optimization that made per-comment reads cheaper would silently make this
  new requirement easy to miss.
- `state.json` gains one more top-level field existing docs don't have;
  `DocState.shared_note` defaults to `None`, so every doc without one
  behaves exactly as before this ADR.
- `POST /api/docs` creates the `notatka-wspolna` section for every doc from
  the start, alongside `general`/`artifacts`, with no browser action needed;
  `POST /api/shared-note/section` exists as a backfill path for a doc that
  doesn't have the section yet.
