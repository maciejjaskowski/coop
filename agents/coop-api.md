# Coop Hub HTTP API Reference

The hub serves every doc from one shared, long-lived process on one port,
`localhost:7010`. All paths below are relative to `http://127.0.0.1:7010`.
This is the same-machine default for an agent (like Claude Code) reading
this file straight off disk; an agent reached over the network or in a
different sandbox/container (e.g. the pi-rpc bridge's `pi` subprocess)
should instead `GET /api/agents.md` from its own configured hub URL, which
serves this same file with the addresses above substituted for whichever
host/port actually answered that request.

## Creating a doc

```
POST /api/docs
{"title": "Human title", "group": "<optional-group-slug>", "language": "<optional pl|en>"}
→ {"slug": "...", "slug_shortened": false}
```

The slug is deduped against existing slugs server-side. A slug longer than `slug.max_length` (config.yaml, env `INTERACTIVE_DOCS_SLUG_MAX_LENGTH`, default 100) is truncated, so a long title never fails with HTTP 500. `slug_shortened` is `true` when that truncation happened; the hub landing page then shows a notice. A dedupe suffix does not set it. The optional `language` (a language tag such as `pl` or `pl-PL`) chooses the language of the starter section titles and texts (ADR 0054, `_template/messages/<language>.json`); an absent or unsupported language gives English. The hub landing page sends the UI language. This creates
`state.json` with a starter `general` section, an `artifacts` section, and
the reserved shared-note section. `GET /<slug>/doc.html` serves
`_template/doc.html` live, substituting title (HTML-escaped)/slug per request in one pass, so a
placeholder inside a title stays literal text — there is no
per-doc copy to create separately. A slug outside `[a-z0-9-]` (for example a
hand-made directory name), and an unknown slug, get `404` with a styled HTML page
(`_template/not-found.html`) that links back to the doc list; API routes keep the JSON error. The same page answers any other unknown path outside `/api/` (`/<slug>/`, `/<slug>`, `/<slug>/state.json`, `/<slug>/doc.html/`) when the request accepts `text/html` (media type matched case-insensitively, `q=0`, negative or non-finite `q` such as `inf` or `nan` counts as refused; an empty or unparsable `q` counts as 1; `*/*` and `text/*` do not count as HTML, only `text/html` itself does); otherwise the JSON error stays. `/api` and everything under `/api/` always get the JSON error.
`GET /api/docs` omits folders whose name fails the slug pattern `[a-z0-9-]`, active and archived.

The hub's landing page (`http://127.0.0.1:7010/`) exposes the same creation
flow through its "new thread" field.

## Sections and items

```
POST /api/section {doc, title, html?, agent_id} → {ok, id}
POST /api/item    {doc, parent_id, title, html?, agent_id} → {ok, id}
```

`POST /api/section` slugifies `title` into a kebab-case id, dedupes it
document-wide, and appends a top-level section. `POST /api/item` adds a
nested item (legacy; removed from the browser UI, see `agents/prd.md` §4.2.1) under `parent_id`, which may be any existing
section/item id anywhere in the doc (resolved recursively).

**Section/item ids are the whole addressing scheme** — a comment only ever
carries `section_id`. Don't invent ids yourself when creating from the agent
side; let the endpoint slugify/dedupe and use the id it returns.

## History and search

```
GET /api/history?doc=<slug>&q=<text>
GET /api/history?doc=<slug>&section_id=<id>
GET /api/history?doc=<slug>&section_id=<id>&index=<n>
```

Snapshots come from `PUT /api/section/html` (see "Rewriting a section's html"; ADR 0048). Each snapshot is `{html, ts, author?}`: `author` is the `agent_id` of the call that wrote that `html` (ADR 0050), not of the call that replaced it; `ts` is when it was written. Both are absent or approximate for text never written through the endpoint. The target keeps `html_author` and `html_ts` for its current `html`. `history` is oldest-first. `history.max_entries` in `config.yaml` (default 200 per target, decision 2026-12-06; 0 = unlimited) bounds it: the oldest entries are dropped on the next write to that target, so a target that holds more is cut then, not before. A version number is `index + 1`; the current `html` is the last version.

`GET /api/history?q=` searches (case-insensitive, html tags stripped)
current sections, history entries, comments (also those in `comments.jsonl` not yet in `state.json`) and replies. A `<script>` in html shows as `[script removed: <code>]`. It returns
`{doc, q, matches: [{kind, section_id, section_title, index, id, snippet,
ts, author}]}`; `kind` is `section`, `history`, `comment` or `reply`;
`index` is set only for `history`. At most `history.search_max_matches` matches, each snippet `history.search_snippet_radius` characters around the hit.
With `section_id` only, it lists that section's versions:
`{doc, section_id, max_entries, versions: [{index, ts, author}]}`; `max_entries` is
`history.max_entries` (0 = unlimited), which the browser uses to show "older versions may have been removed" when a target holds that many versions; with `section_id` and `index`, it returns one
version `{html, ts, author}`; unknown ids give 404.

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
no-op apart from refreshing `last_seen`. Only a human clears a listener, via
the hub UI; no agent-facing endpoint removes one, and the server never
removes one by timeout.

### Heartbeat

```
POST /api/heartbeat {doc, agent_id} → {ok}
```

Sets `last_seen` on your listener entry. Send it periodically (every 30
seconds) while you watch a doc. The interval is the agent's or bridge's own setting (the bridge uses `PI_BRIDGE_HEARTBEAT_INTERVAL`); the hub has no such setting. 400 if `doc` or `agent_id` is missing; 404
`unknown listener` if you are not registered (for example a human cleared you).
It never re-adds a listener.

Each listener in `GET /api/docs[].listeners` and `GET /api/state.listeners` is
`{agent_id, registered_at, last_seen, silent, silent_seconds}`. `silent` is true
when no heartbeat arrived for the silence timeout (`liveness.silence_timeout_seconds` in
`config.yaml`, default 120; env `INTERACTIVE_DOCS_LIVENESS_SILENCE_TIMEOUT_SECONDS`,
or the older `INTERACTIVE_DOCS_AGENT_SILENCE_TIMEOUT`); `silent_seconds` is an int only when
silent, else null. `GET /api/state` and each `GET /api/docs` item also carry
`agent_silent_seconds`: the smallest `silent_seconds` when the doc has
listeners and all are silent, else null. A new heartbeat makes you live again.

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
  section directly (`new_item_title`, a legacy sub-thread, is no longer sent); `text` is its first comment.
  The pi-rpc bridge reacts to it by calling `POST /api/section` (or
  `POST /api/item` under `section_id`) with its `agent_id`, then lands and
  replies under the returned id. If the hub refuses the creation (for
  example a title with no valid slug), the bridge lands the comment in
  `general` and replies there that the section was not created and why; it
  does not feed the comment to Pi.
- `parent_comment_id` — set alongside `new_item_title` when the new
  legacy sub-thread was itself spawned from an existing comment.
- `tag_request` — the browser is requesting a tag change (see below).
- `"type": "agent_instructions_changed"` — the owner changed the agent instructions; see "Agent instructions" below. Carries no `section_id`/`text`.
- `"type": "stop_listening"` — see below; carries `agent_id` of the listener
  being asked to stop, and no `section_id`/`text`.
- `"type": "hand_over_request"` — see below; carries `agent_id` of the listener
  asked to hand over, and a `text` with the steps. No `section_id`.

**Always pass `agent_id`** on `/api/reply`, `/api/section`, and `/api/item`.
Omitting it means that call's response-time metric is silently never
recorded.

### `stop_listening`

If the line's `agent_id` matches the calling agent's own, that agent should
stop watching the doc. If it names a different `agent_id`, ignore the line —
it isn't addressed to you. No endpoint exists to clear a listener yourself;
only a human does that from the hub UI (the home page or the thread page). Don't re-`POST /api/listen` for that
doc unless asked again.

### `hand_over_request`

The owner asks one listener to hand the thread over (ADR 0056). If the line's
`agent_id` is yours, refresh the shared note and answer; otherwise ignore it.

```
POST /api/shared-note/propose {doc, text}
POST /api/hand-over/answer {doc, hand_over_id, agent_id}
```

`hand_over_id` is the `id` of the `hand_over_request` line. The answer appends
a `hand_over_answer` control line; 404 `unknown hand_over_id` for an unknown
request and 409 `hand-over is not pending` for one that is already `done` or
`timed_out`. Do not stop yourself: the owner stops the old listener after
accepting or skipping the proposed note. `POST /api/hand-over`
`{doc, agent_id}` (browser) appends the request; it returns the open request's
`id` if one is pending for that listener, and 404 `unknown listener` for an
`agent_id` that is not registered. `GET /api/hand-over?doc=<slug>` returns
`{"hand_over": <view or null>}` (400 without `doc` or with a bad slug, 404 `unknown doc`; no side effect, it
does not mark replies read); `POST /api/hand-over` and `POST /api/hand-over/answer` also answer 400 `bad doc slug`.
The bridge reads this narrow route, not the whole state. `GET /api/state` adds
`hand_over: {id, agent_id, requested_ts, status}` while a request is open;
`status` is `pending`, `done` (answered) or `timed_out` (no answer within
`hand_over.timeout_seconds`, config.yaml, env `INTERACTIVE_DOCS_HAND_OVER_TIMEOUT_SECONDS`, default 300).
The field is absent once a `stop_listening` line for that agent follows the request.

The pi-rpc bridge does both steps itself, and only while the request is still pending: it asks pi for the updated note, proposes it, and answers. When pi is paused, crashes, posts its own reply, returns an empty note, or the hub refuses the proposal, the bridge replies in `general` with the reason and still answers, with no proposal.

```
GET /api/onboarding?doc=<slug> → {"command": "..."}
```

Returns the text the owner copies to start a fresh agent for the thread. The
hub starts no process. The fresh agent reads everything through the API.
Every URL in the text starts with the request's base URL plus the path prefix
that a reverse proxy sends in the `X-Forwarded-Prefix` header (for example
`/coop`); with no header, a value that is not a plain path, or a value longer
than `public_url.max_prefix_length` in `config.yaml` (env
`INTERACTIVE_DOCS_PUBLIC_URL_MAX_PREFIX_LENGTH`, default 200), the text is
unchanged. `GET /api/agents.md` does the same.
The text also tells the agent to read `GET /api/agent-instructions?doc=<slug>`
at start and again after each `agent_instructions_changed` line.

## Agent instructions

The owner writes rules for the agent in the thread page (ADR 0056). They are
stored per doc as a list of variants; exactly one variant is active (an empty
list means no extra instructions). They add to `SKILL.md` and never replace it.

```
GET /api/agent-instructions?doc=<slug>
→ {"variants": [{id, name, text, active, hooks}], "active": {…} | null,
   "updated_ts": "…" | null, "hook_events": ["before_reply", "on_comment", "on_stop"],
   "limits": {max_variants, max_name_length, max_text_length, max_hook_text_length}}
```

Read `active` at start and again after every `agent_instructions_changed`
line. `active.text` is the rule text. `active.hooks` maps a hook event to extra
text you apply at that moment: `before_reply` (before you post a reply),
`on_comment` (when a comment arrives), `on_stop` (before you stop watching).
The read never fails for a bad stored variant: an invalid variant is dropped.

```
PUT /api/agent-instructions {doc, variants: [{id?, name, text, active, hooks?}]}
→ {"ok": true, "changed": bool, …same body as the GET}
```

Browser-only by convention: the agent never calls `PUT`. The server does not
enforce this yet; the owner-request marker of ADR 0057 (Proposed) will, once
it is accepted. The whole list is replaced.
Answers: `404 {"error": "unknown doc"}` when the doc does not exist;
`400 {"error": "agent-instructions needs doc"}` when `doc` is missing or
empty; `400 {"error": "bad doc slug"}` when the slug is not valid; `400` when
`variants` is missing, when two variants share an id, or when the list is not
empty and does not hold exactly one active variant; `400` when a size limit is
exceeded (`limits` in the `GET` body: `max_variants`, `max_name_length`,
`max_text_length`, `max_hook_text_length`; set in `config.yaml`, env override
`INTERACTIVE_DOCS_AGENT_INSTRUCTIONS_<KEY>`). `GET` answers `404` and the two
doc `400` answers the same way. A save that changes nothing writes no
line. A change appends one `agent_instructions_changed` line to
`comments.jsonl`: `{"type", "doc", "id", "ts", "template_version", "shared_note"}`.
`GET /api/instructions` (the `SKILL.md` proxy, ADR 0022) is a different
endpoint and is unchanged. The pi-rpc bridge reads the same endpoint and puts
the active text and hooks before the next comment it sends, whenever they
differ from what that doc's `pi` process last received. A comment that starts
with `/` (a pi slash command) is sent unchanged; the block goes with the next
normal comment.

## Tags

```
POST /api/tags {doc, section_id, tag_request, ...}
```

This only appends a control line (the `tag_request` notification above) — it
does **not** modify `state.json`. No endpoint applies a tag change to a
section; see "Direct file fallback" below for the mechanics of applying one.

An optional client `id` must match the same format as a comment `id`
(`[A-Za-z0-9_-]{1,64}`, see "Browser comment POST is idempotent"). Any other
`id`, including an empty one, one with a newline, or one that is not a string
(number, boolean, list, object), gets `400 {"error": "bad comment id"}` and
nothing is stored. A null or absent `id` gets a generated hex id. The `id` is
the daemon cursor `since_id`, so the hub refuses a bad one.

## Browser comment POST is idempotent

```
POST /api/comment {doc, section_id, text, id?} → {ok, id}
```

Sent by the browser outbox. A second POST with an `id` already in
`comments.jsonl` returns ok and appends nothing, so an outbox retry never
duplicates a comment.

A client `id` must match `[A-Za-z0-9_-]{1,64}` (letters, digits, `_`, `-`;
at most 64 characters; this covers the UUID and fallback ids the browser
makes). Any other `id`, including an empty one, one with a newline, or one that is
not a string (number, boolean, list, object), gets
`400 {"error": "bad comment id"}` and nothing is stored. The pi bridge
puts this id in its prompt prefix (ADR 0044), so the hub refuses a bad one.
An absent or `null` `id` gets a generated hex id, stored and returned.

The outbox timing values come from the `outbox` section of `config.yaml`
(path: `INTERACTIVE_DOCS_CONFIG`, per-key override:
`INTERACTIVE_DOCS_OUTBOX_<KEY>`).

The draft values (`save_debounce_ms`, `storage_key_prefix`) come from the
`drafts` section of the same file (per-key override:
`INTERACTIVE_DOCS_DRAFTS_<KEY>`). A draft is unsent comment text kept only in
the browser; it is not sent to the hub and is separate from the outbox.

The display timings of the page (poll intervals of state, notes, metrics and
tasks, the ToC clock, the search debounce and highlight, the resolve save error
toast, the hand-over copied and confirm times, the poll interval of the list
and archive pages, the scroll save and restore delays of the list page) come
from the `ui` section of the same file (per-key override:
`INTERACTIVE_DOCS_UI_<KEY>`). The hub injects them into `doc.html`,
`index.html` and `archive.html` as `{{UI_CONFIG}}`.

## Landing a comment

```
POST /api/comment/land {doc, section_id, comment_id} → {ok, id}
```

Looks up the comment already present in `comments.jsonl` by id (read-only)
and appends it into that section's `comments` array in `state.json`,
idempotently (safe to call more than once for the same `comment_id`),
bumping `version`. This is what makes a comment visibly show up in the doc
within one poll cycle — land before deciding how to react to it. Landing sets
the comment's `agent_state` to `received` (see "Replying"); a repeated landing
never lowers a later state.

## Replying

```
POST /api/reply {doc, section_id, text, agent_id, implementation_status?, awaiting_user_input?,
                 comment_id?, comment_state?, evidence?, kind?}
→ {ok, id}
```

`kind` (ADR 0047) is an optional plain string stored on the reply. Absent or `null` is an ordinary reply; `"thinking"` marks a model's intermediate reasoning, which the hub UI shows collapsed. The value is not validated by the hub and cannot be cleared later.

Appends to `replies`, bumps `version`, and writes `state.json` itself —
`id`/`ts` are server-generated. `text` may be empty/omitted for a
status-only call, as long as at least one status field is set.

- `evidence` (ADR 0055) — optional list of `{url?, section_id?, quote?}`; each
  item needs `url` or `section_id` (400 otherwise). The browser shows it under
  the reply; a `section_id` link opens that section inside the app. Attach it
  when the reply states a fact about code, data or another section.
- `implementation_status` — a free string (e.g. `"in-progress"`). Presence
  of the key, decides whether it's touched.
- `awaiting_user_input` — `{"active": true, "note": "..."}`. Same
  presence-decides-touch rule. Can also be cleared by the browser directly
  via `POST /api/awaiting/clear {doc, section_id}` — no agent action needed
  in response to that.

- `comment_id` + `comment_state` (`"working"` or `"answered"`) — sets the
  `agent_state` of that landed comment in the section (`received` →
  `working` → `answered`; states only move forward; `agent_state_ts` is set).
  `comment_id` with `text` and no `comment_state` means `answered`.
  `comment_id` with `comment_state` and no text is valid (a "working" marker,
  no reply appended). Unknown `comment_id` → 404. Absent `agent_state` on a
  comment means only sent.

An agent reply with `text` in a Resolved section (also a reply to an item or tab
inside it) clears `resolved` and sets `resolved_ts` in the same write (ADR 0053);
the browser then shows the updated dot on a collapsed section. A status-only call
does not reopen.

## Resolving a section

```
PUT /api/section/resolved {doc, section_id, resolved}
→ {ok}
```

Owner endpoint (ADR 0053): the browser calls it. A body that has `agent_id` is an
agent call and gets 403. It sets `resolved` (boolean) and `resolved_ts` on a
top-level section and bumps `version` by exactly 1. 400 for `general`, `artifacts`
and `notatka-wspolna`, or a missing `doc`/`section_id`/`resolved`; 404 `unknown doc` /
`unknown section_id` (an item or tab id is not a top-level section). The 403 check on `agent_id` is a marker, not authentication (the hub has no auth, ADR 0008). The reserved-id 400 is answered before the doc lookup, so an unknown doc with `general` is 400, not 404. `GET /api/state`
returns both fields; a section without them is not Resolved. "Hide outdated" in the
browser collapses the Resolved sections.

## Rewriting a section's html

```
PUT /api/section/html {doc, section_id, html, agent_id?}
→ {ok}
```

Replaces the `html` of any existing section/item (`section_id` is resolved
recursively, same as `/api/reply`). When the new `html` differs from the old
one and the old `html` is non-empty, the server first appends `{html, ts}` of the old `html` to that
section's `history` array (the "Previous versions" list in the browser), then
sets the new `html` and bumps `version` by exactly 1. Sending the same `html`
again is a no-op (no snapshot, no version bump). `html` is required; an empty
string is a valid replacement. The reserved shared-note section
(`notatka-wspolna`) is rejected with 400: the shared note's text lives in
`shared_note` and changes only through `PUT /api/shared-note` or the
`/api/shared-note/propose` diff flow. 400 also on a missing `doc`/`section_id`/`html`,
404 `unknown doc` / `unknown section_id`.

Use this for "edit directly" reactions and to keep the "Decisions" and "Open
questions" sections current (see `SKILL.md`, step 7).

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

The first non-heading line of the shared note is the thread's purpose: one plain sentence that says what the thread is for, with no markdown in it.
The thread bar shows that line as the purpose line. Example:

```
# Context
Decide how the export job retries failed uploads.

More detail follows here.
```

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

## Rendered markdown

`<script>`, inline handlers, `javascript:` links and the `style` attribute are stripped from comment and reply markdown (ADR 0051). A d3 chart must go through `PUT /api/section/html`.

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
