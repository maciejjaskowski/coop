# Coop Hub HTTP API Reference

This is the single source of truth for the interactive-doc hub's HTTP API,
shared by every agent that reacts to comments on a living doc (Claude Code,
the pi-rpc bridge, and any future reactor). It is agent-agnostic: it
describes exact endpoint contracts only, not any one agent's own
watch/dispatch/decision workflow. An agent-specific doc (root `SKILL.md` for
Claude Code, `scripts/bridges/pi_skill_prompt.md` for pi) points here instead
of duplicating this content — if you change a field name or an endpoint's
behavior, change it here first.

The hub serves every doc from one shared, long-lived process on one port,
`localhost:7010`. All paths below are relative to `http://127.0.0.1:7010`.

## Creating a doc

```
POST /api/docs
{"title": "Human title", "group": "<optional-group-slug>"}
→ {"slug": "..."}
```

The slug is deduped against existing slugs server-side. This creates
`state.json` with a starter `general` section, an `artifacts` section, and
the reserved shared-note section. `GET /<slug>/doc.html` serves
`_template/doc.html` live, substituting title/slug per request — there is no
per-doc copy to create separately.

The hub's landing page (`http://127.0.0.1:7010/`) exposes the same creation
flow through its "new thread" field.

## Sections and items

```
POST /api/section {doc, title, html?, agent_id} → {ok, id}
POST /api/item    {doc, parent_id, title, html?, agent_id} → {ok, id}
```

`POST /api/section` slugifies `title` into a kebab-case id, dedupes it
document-wide, and appends a top-level section. `POST /api/item` adds a
nested item/sub-thread under `parent_id`, which may be any existing
section/item id anywhere in the doc (resolved recursively).

**Section/item ids are the whole addressing scheme** — a comment only ever
carries `section_id`. Don't invent ids yourself when creating from the agent
side; let the endpoint slugify/dedupe and use the id it returns.

## Reading comments (catch-up)

```
GET /api/comments?doc=<slug>&since_id=<id>
```

Omit `since_id` to get everything from the start. Returns comment/control
lines in order. A stale/unknown `since_id` returns 404 with
`{"error": "unknown since_id", "first_id", "last_id"}` — this must be
surfaced, never silently treated as "nothing new."

This is a stateless read endpoint: it does not register anything and can be
called repeatedly (e.g. every catch-up cycle) with no side effects.

## Registering as a listener

```
POST /api/listen {doc, agent_id}
```

Add-only and idempotent — calling it again with the same `agent_id` is a
no-op. Only a human clears a listener, via the hub UI; no agent-facing
endpoint removes one.

## Watching a group of docs

```
POST /api/listen-group {group, agent_id}
GET  /api/docs?group=<group>
```

`POST /api/listen-group` registers the given `agent_id` as a listener on the
group itself. `GET /api/docs?group=<group>` returns every doc currently in
the group, each with its `slug`, so a watcher can pick up every doc without
knowing slugs in advance. Neither call starts any per-doc watch — that's a
separate step for whichever per-doc read mechanism the calling agent uses.

## Notification line shape

A notification/comment line (from `GET /api/comments` or from tailing
`comments.jsonl` directly) is:

```
{"id", "doc", "section_id", "text", "ts"}
```

possibly carrying one or more of:

- `new_item_title` / `new_section_title` — the browser created a new
  sub-thread/section directly; `text` is its first comment.
- `parent_comment_id` — set alongside `new_item_title` when the new
  sub-thread was itself spawned from an existing comment.
- `tag_request` — the browser is requesting a tag change (see below).
- `"type": "stop_listening"` — see below; carries `agent_id` of the listener
  being asked to stop, and no `section_id`/`text`.

**Always pass `agent_id`** on `/api/reply`, `/api/section`, and `/api/item`.
Omitting it means that call's response-time metric is silently never
recorded.

### `stop_listening`

If the line's `agent_id` matches the calling agent's own, that agent should
stop watching the doc. If it names a different `agent_id`, ignore the line —
it isn't addressed to you. No endpoint exists to clear a listener yourself;
only a human does that from the hub UI. Don't re-`POST /api/listen` for that
doc unless asked again.

## Tags

```
POST /api/tags {doc, section_id, tag_request, ...}
```

This only appends a control line (the `tag_request` notification above) — it
does **not** modify `state.json`. No endpoint applies a tag change to a
section; see "Direct file fallback" below for the mechanics of applying one.

## Landing a comment

```
POST /api/comment/land {doc, section_id, comment_id} → {ok, id}
```

Looks up the comment already present in `comments.jsonl` by id (read-only)
and appends it into that section's `comments` array in `state.json`,
idempotently (safe to call more than once for the same `comment_id`),
bumping `version`. This is what makes a comment visibly show up in the doc
within one poll cycle — land before deciding how to react to it.

## Replying

```
POST /api/reply {doc, section_id, text, agent_id, implementation_status?, awaiting_user_input?}
→ {ok, id}
```

Appends to `replies`, bumps `version`, and writes `state.json` itself —
`id`/`ts` are server-generated. `text` may be empty/omitted for a
status-only call, as long as at least one status field is set.

- `implementation_status` — a free string (e.g. `"in-progress"`). Presence
  of the key, not its value, decides whether it's touched.
- `awaiting_user_input` — `{"active": true, "note": "..."}`. Same
  presence-decides-touch rule. Can also be cleared by the browser directly
  via `POST /api/awaiting/clear {doc, section_id}` — no agent action needed
  in response to that.

There is no endpoint for rewriting an existing section's rendered `html`
content ("edit directly" as opposed to "discuss") — see "Direct file
fallback" below.

## Shared note

Every comment/`tag_request`/`stop_listening`/`task_done` line (from either
`tail -F` or `GET /api/comments`) already carries a `shared_note` field — a
snapshot of the doc's `shared_note.text` at the moment that line was
written. That is the normal way to read it; no separate call is needed
before reacting to a comment you just received.

```
GET /api/state?doc=<slug>
```

Fall back to this only when there is no recent line to read `shared_note`
from yet (e.g. the moment you start watching a doc that already has a note
and no new comment has arrived since).

```
POST /api/shared-note/propose {doc, text}
```

Proposes a replacement for the user to review as a diff — never overwrites
the note directly. The user applies it via the hub UI
(`PUT /api/shared-note`, browser-only); applying it never itself produces a
notification line.

## Tasks

```
GET  /api/tasks?doc=<slug>
POST /api/tasks {doc, name, agent_id}
POST /api/tasks/{id}/status {doc, status}   # status ∈ new / in-progress / review
```

Only the browser may mark a task done, via `POST /api/tasks/{id}/complete` —
don't call that endpoint yourself.

## Notes

`notes.json` is exclusively browser↔server. No agent-facing route reads or
writes it, and an agent should never read or write that file directly
either.

## Attachments

- **Browser-uploaded images**, attached via a comment/reply/section/item
  form's 📎 control or drag&drop/paste, go through
  `POST /api/attachment`, client-side-filtered to images, and land in
  `uploads/`. The browser splices `![](<url>)` into the comment text itself
  — an agent never calls this endpoint; the markdown just shows up as part
  of the comment text already delivered via `comments.jsonl`/
  `GET /api/comments`.
- **Agent-authored attachments** are written directly as files under
  `$INTERACTIVE_DOCS_DATA/<doc>/attachments/`, using a normal file-edit
  tool — there is no upload endpoint for agent-authored files.
  `attachments/` serves any file inline unrestricted, unlike the
  browser-only `uploads/` dir, which forces a download unless the extension
  is a trusted image type (`.png/.jpg/.jpeg/.gif/.webp/.svg`).

## Archiving

```
POST /api/docs/archive {doc, archived: true|false}
```

Browser-driven via the hub UI's archive button. An agent should call this
only when a human explicitly asks for it in chat.

## Metrics

```
GET /api/metrics?doc=<slug>
GET /api/metrics/cache-creation-series?doc=<slug>&agent_id=<id>
```

Read-only, informational. Not part of the comment-reaction loop.

## Direct file fallback

A small number of operations have no API endpoint at all. These are direct
edits to `$INTERACTIVE_DOCS_DATA/<doc>/state.json` (or, for live
notification, a direct file tail) rather than HTTP calls:

- **Applying a `tag_request`.** `POST /api/tags` only queues the request (see
  above). To apply it: open `state.json`, find the section by `section_id`
  (tags are section-level only), set `tags` (full replace) and
  `tags_request_id` (to the request's `id`, so the browser's optimistic UI
  can confirm it), bump `version`, write back. If several `tag_request`
  lines arrive before you process them, only the latest matters.
- **Editing an existing section's `html`.** No endpoint rewrites arbitrary
  section content. Edit `state.json` directly, bump `version`, write back;
  confirm separately via `POST /api/reply` if a human is watching for
  confirmation.
- **Setting `spawned_from_comment_id` on a freshly created item.**
  `POST /api/item` has no field for this. After creating the item and
  getting its `id` back, open `state.json`, find that item, set
  `spawned_from_comment_id` to the triggering line's `parent_comment_id`,
  bump `version`, write back. Skip this if `parent_comment_id` is absent
  from the triggering line.
- **Live notification of new comments.** No push/websocket endpoint exists.
  `tail -n 0 -F $INTERACTIVE_DOCS_DATA/<slug>/comments.jsonl` is the
  documented way to be notified of a new line as it's written. Catching up
  on anything missed still goes through `GET /api/comments` first, never by
  reading the file's backlog directly.
