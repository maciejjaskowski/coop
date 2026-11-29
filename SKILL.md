---
name: coop
description: Build an HTML document (d3.js) where the user can leave a comment on any section; comments persist via a small HTTP API, and Claude Code picks each one up automatically — mid-conversation, tagged with the exact section it belongs to — and either edits the document live or replies in a discussion thread under that section, through the same API. Use when the user wants an interactive/living document, a report they can annotate, or a design doc they can argue with section-by-section instead of over chat.
---

# Coop

A document where commenting on a section is itself the way the user drives Claude Code's next edit. The comment reaches Claude Code through a file Claude is watching; everything else — posting replies, landing comments, creating sections/items, setting tags, archiving, tasks, notes, attachments — goes through the hub's HTTP API, not direct file edits.

Every doc this skill creates is a page in one shared, long-lived **hub**. The hub serves every doc on the same port, `localhost:7010`. 



## Source of truth: the code, not this file

What a document can actually render — how items/tabs/d3 work, what `runScripts()` does — is decided entirely by `_template/doc.html`'s own JS. Before filling in anything beyond a single flat prose section, open `_template/doc.html` and read the rendering function for the shape you need, rather than trusting a paragraph below.

## When to use this vs. a plain report

Use `interactive-doc` when the user will iterate on the document with you in the same sitting. For a one-shot report nobody will comment on, just write a static HTML file instead.

## Build it

### 1. Make sure the hub is running

```bash
~/interactive-docs/start-hub.sh
```
Safe to run every time — no-op if already up.

### 2. Create the doc

```bash
curl -s -X POST http://127.0.0.1:7010/api/docs \
  -H "Content-Type: application/json" \
  -d '{"title": "Human title", "group": "<optional-group-slug>"}'
```
Returns `{"slug": "..."}` (deduped against existing slugs server-side). This creates `state.json` with a starter `general` section, an `artifacts` section (for listing files/reports produced while working the doc — keep it, only add to it), and the reserved shared-note section. No `doc.html` to copy — `GET /<slug>/doc.html` serves `_template/doc.html` live, substituting title/slug per request.

The user can also do this from the hub's landing page (`http://127.0.0.1:7010/`) via its "new thread" field — same effect.

### 3. Add content

- Add a section: `POST /api/section {doc, title, html?, agent_id}` → `{ok, id}`. The server slugifies `title` into a kebab-case id, dedupes it document-wide, and appends a top-level section.
- Add a nested item/sub-thread: `POST /api/item {doc, parent_id, title, html?, agent_id}` → `{ok, id}`. `parent_id` is any existing section/item id anywhere in the doc, resolved recursively.
- **Section/item ids are the whole addressing scheme** — a comment only ever carries `section_id`. Don't invent ids yourself when creating from the agent side; let the endpoint slugify/dedupe.
- The browser can also create a new sub-thread or top-level section directly (its "+ Start a new sub-thread" / "+ Add a new section" controls) — these arrive to you as comment notifications (see step 5) carrying `new_item_title` / `new_section_title`, which you react to by calling the same two endpoints above.

### 4. Open it

```bash
xdg-open http://127.0.0.1:7010/<slug>/doc.html
```
If that fails (headless box), report the URL to the user instead.

### 5. Watch for comments — in real time, not by polling yourself

Each doc has its own `comments.jsonl`. Watching N docs means N separate `tail -F` processes.

**Catch up first, every time (including every re-arm after a Monitor expiry), via the API, not by reading the file yourself:**
```bash
curl -s "http://127.0.0.1:7010/api/comments?doc=<slug>&since_id=<id>"
```
Omit `since_id` if you have none yet. Land whatever comes back, in order, through the step-6 reaction logic, then start tailing for what's next. A stale/unknown `since_id` 404s with `{"error": "unknown since_id", "first_id", "last_id"}` — surface this rather than silently treating it as "nothing new".

**Live notification has no API** (no push/websocket endpoint) — this is the one place direct file-tailing is the documented approach:
```bash
tail -n 0 -F $INTERACTIVE_DOCS_DATA/<slug>/comments.jsonl
```
Use the Monitor tool for this, not plain Bash `run_in_background` (which only notifies on process exit, and `tail -F` never exits). Register one Monitor call per doc being watched. Re-arm after each Monitor timeout (max 30 min) — and re-run the catch-up `curl` above before each re-arm.

Register yourself as a listener once per doc (add-only, idempotent):
```bash
curl -s -X POST http://127.0.0.1:7010/api/listen \
  -H "Content-Type: application/json" \
  -d '{"doc": "<slug>", "agent_id": "<id>"}'
```
`<id>` is `$CLAUDE_CODE_SESSION_ID` if set, else a generated fallback. Only a human clears a listener from the hub UI — you never call that endpoint yourself.

**Watching a group of docs:** a doc can be created with a `group` slug (step 2). To follow every doc in a group without already knowing their slugs:
```bash
curl -s -X POST http://127.0.0.1:7010/api/listen-group \
  -H "Content-Type: application/json" -d '{"group": "<group>", "agent_id": "<id>"}'
curl -s "http://127.0.0.1:7010/api/docs?group=<group>"
```
then start a per-doc watch (as above) for each returned doc, and separately Monitor `tail -n 0 -F $INTERACTIVE_DOCS_DATA/_groups/<group>/events.jsonl` for `{"type": "new_doc", "slug", ...}` (start a new per-doc watch) and `{"type": "archived", "slug", ...}` (stop watching that doc) events.

### 6. React to each comment

A notification line is `{"id", "doc", "section_id", "text", "ts"}`, possibly with `new_item_title`/`new_section_title` (browser-created sub-thread/section — see step 3), `parent_comment_id`, `tag_request` fields, or `"type": "stop_listening"`. Check in this order: `stop_listening`, `tag_request`, `new_section_title`, `new_item_title`, then normal comment.

**Always pass `agent_id`** (the id you registered with in step 5) on `/api/reply`, `/api/section`, `/api/item` — omitting it means that call's response-time metric is silently never recorded.

- **`stop_listening`:** if its `agent_id` matches yours, stop your `tail -F`/Monitor for that doc. Optionally confirm: `POST /api/reply {doc, section_id: <first section's id>, text: "Stopped listening...", agent_id}`. Don't re-`POST /api/listen` unless asked again. If it's a different `agent_id`, ignore the line.

- **`tag_request`:** `POST /api/tags` is how the browser *requests* a tag change — it only appends the control line, it does not touch `state.json` itself. **No API applies a tag change to a section** — apply it yourself: open `$INTERACTIVE_DOCS_DATA/<doc>/state.json`, find the section by `section_id` (tags are section-level only), set `tags` (full replace) and `tags_request_id` (to the request's `id`, so the browser's optimistic UI can confirm it), bump `version`, write back. If several arrive before you process them, only the latest matters.

- **New top-level section from browser (`new_section_title`):** `POST /api/section {doc, title: new_section_title, agent_id}` → use the returned `id` as `section_id`, then continue with the normal-comment flow below (the carried `text` is its first comment).

- **New sub-thread from browser (`new_item_title`):** `POST /api/item {doc, parent_id: section_id, title: new_item_title, agent_id}` → use the returned `id`, then continue with the normal-comment flow below. If the line also carries `parent_comment_id`, `/api/item` has no field for it — set it yourself as a small direct edit: open `state.json`, find the item you just created by its returned `id`, set `spawned_from_comment_id: parent_comment_id`, bump `version`, write back (this drives the "↩ from comment" badge). Skip this if `parent_comment_id` is absent.

- **Normal comment:**
  1. Land it: `POST /api/comment/land {doc, section_id, comment_id: <the notification's "id">}` → `{ok, id}`. This looks up the comment already in `comments.jsonl` by id (read-only) and appends it into that section's `comments` array in `state.json`, idempotently, bumping `version` — this is what makes the comment visibly show up within one poll cycle. Do this before deciding how to react, so the user's comment appears right away.
  2. Decide how to react:
     - **Edit directly** (clear instruction, e.g. "change this to X"): edit that section's `html` directly in `$INTERACTIVE_DOCS_DATA/<doc>/state.json`, bump `version`, write back — there is no API for editing a section's rendered content, this is still a direct file edit (no endpoint covers arbitrary `html` rewrites on an existing section). Then separately call `POST /api/reply {doc, section_id, text: "Done — ...", agent_id}` to confirm.
     - **Discuss** (question, ambiguous, tradeoff): just `POST /api/reply {doc, section_id, text, agent_id}` → `{ok, id}`. This appends to `replies`, bumps `version`, and writes `state.json` itself — `id`/`ts` are server-generated.
     - `POST /api/reply` can also set status fields in the same call, by including the key (presence, not value, decides whether it's touched): `implementation_status` (a free string, e.g. `"in-progress"`) and/or `awaiting_user_input` (`{"active": true, "note": "..."}`) — can be status-only (omit/empty `text`). `awaiting_user_input` can also be cleared by the browser directly via `POST /api/awaiting/clear {doc, section_id}` — you don't need to react to that.

Keep replies short — one or two sentences, or the edit itself speaking for it.

### Other API-first behaviors

- **Shared note** (a doc-wide field the user edits, which you must read before replying to anything in that doc, but are never notified about): every comment/`tag_request`/`stop_listening`/`task_done` line you receive (live via `tail -F`, or via `GET /api/comments` catch-up) already carries a `shared_note` field — a snapshot of the doc's current `shared_note.text` at the moment that line was written. That's the normal way to see it; no separate call needed before reacting to a comment you just received. Fall back to `GET /api/state?doc=<slug>` (`shared_note.text`) only when you have no recent line to read it from yet — e.g. the moment you start watching a doc that already has a note and no new comment has arrived. To propose a replacement for the user to review as a diff (non-destructive): `POST /api/shared-note/propose {doc, text}` — never overwrites it directly; the user applies it via the hub UI (`PUT /api/shared-note`, browser-only, and still never itself produces a line/notification).
- **Tasks:** `GET /api/tasks?doc=<slug>`, `POST /api/tasks {doc, name, agent_id}`, `POST /api/tasks/{id}/status {doc, status}` (status ∈ `new`/`in-progress`/`review`). Only the browser may set `done`, via `POST /api/tasks/{id}/complete` — don't call that yourself.
- **Notes** (`notes.json`) are exclusively browser↔server — no agent-facing route touches them; don't read or write that file.
- **Browser-attached images in comments:** every comment/reply/section/item form has a 📎 attach control plus drag&drop/paste, all client-side-filtered to images and uploaded via `POST /api/attachment` to `uploads/`; the browser then splices `![](<url>)` straight into the comment text. You don't call anything for this — the markdown just shows up as part of the comment text you already get via `comments.jsonl`/`/api/comments`.
- **Attachments you author** (as opposed to user uploads) are written directly as files under `$INTERACTIVE_DOCS_DATA/<doc>/attachments/` using your normal file-edit tool, not through an HTTP route — there is no upload endpoint for agent-authored files (`POST /api/attachment` is for browser uploads only). Contrast with the browser-only `uploads/` dir above: `attachments/` serves any file inline unrestricted, while `uploads/` forces a download unless the extension is a trusted image type (`.png/.jpg/.jpeg/.gif/.webp/.svg`).
- **Archiving:** `POST /api/docs/archive {doc, archived: true|false}` — browser-driven via the hub UI button; call it yourself only if the user explicitly asks in chat.
- **Metrics / dashboard:** `GET /api/metrics?doc=<slug>`, `GET /api/metrics/cache-creation-series?doc=<slug>&agent_id=<id>` — read-only, informational, not part of the comment-reaction loop.

### Direct file fallback (only when no API covers it)

- **Live notification of new comments:** no push/websocket API exists — `tail -n 0 -F $INTERACTIVE_DOCS_DATA/<slug>/comments.jsonl` via Monitor (!) is the documented approach (step 5). Catching up on missed lines still goes through `GET /api/comments` first.
- **Applying a `tag_request` to a section:** `POST /api/tags` only queues the request; no endpoint applies it to `state.json`. Edit the section's `tags`/`tags_request_id` directly, bump `version`, write back.
- **Editing an existing section's `html`:** no endpoint rewrites arbitrary section content. Edit `state.json` directly, bump `version`, write back; confirm via `POST /api/reply` separately.
- **Setting `spawned_from_comment_id` on a freshly created item:** `/api/item` doesn't accept this field. Set it with a small direct edit right after creating the item via the API.
