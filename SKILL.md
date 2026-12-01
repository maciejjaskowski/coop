---
name: coop
description: Build an HTML document (d3.js) where the user can leave a comment on any section; comments persist via a small HTTP API, and Claude Code picks each one up automatically — mid-conversation, tagged with the exact section it belongs to — and either edits the document live or replies in a discussion thread under that section, through the same API. Use when the user wants an interactive/living document, a report they can annotate, or a design doc they can argue with section-by-section instead of over chat.
---

# Coop

A document where commenting on a section is itself the way the user drives Claude Code's next edit. The comment reaches Claude Code through a file Claude is watching; everything else — posting replies, landing comments, creating sections/items, setting tags, archiving, tasks, notes, attachments — goes through the hub's HTTP API, not direct file edits.

Every doc this skill creates is a page in one shared, long-lived **hub**. The hub serves every doc on the same port, `localhost:7010` — the same-machine default assumed throughout this file and `agents/coop-api.md`, since Claude Code reads both straight off disk rather than over HTTP.

**Exact endpoint payloads, field names, and the direct-`state.json`-edit mechanics for the cases no endpoint covers all live in `agents/coop-api.md` — read it alongside this file rather than guessing a field name.** This file covers only what's specific to Claude Code's own workflow: when to build a doc at all, and the decision logic for watching and reacting to comments.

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

`POST /api/docs` (see `agents/coop-api.md` for the exact payload and response) — returns a `slug`. The user can also do this from the hub's landing page via its "new thread" field.

### 3. Add content

Use `POST /api/section` / `POST /api/item` (see `agents/coop-api.md` for ids and payloads) to add top-level sections and nested sub-threads. The browser's own "+ Start a new sub-thread" / "+ Add a new section" controls arrive to you as comment notifications (step 6) — react to those by calling the same two endpoints.

### 4. Open it

```bash
xdg-open http://127.0.0.1:7010/<slug>/doc.html
```
If that fails (headless box), report the URL to the user instead.

### 5. Watch for comments — in real time, not by polling yourself

Each doc has its own `comments.jsonl`. Watching N docs means N separate `tail -F` processes.

**Catch up first, every time (including every re-arm after a Monitor expiry), via `GET /api/comments` (see `agents/coop-api.md` for params/404 behavior), not by reading the file yourself.** Land whatever comes back, in order, through the step-6 reaction logic, then start tailing for what's next.

**Live notification has no API** (no push/websocket endpoint) — this is the one place direct file-tailing is the documented approach:
```bash
tail -n 0 -F $INTERACTIVE_DOCS_DATA/<slug>/comments.jsonl
```
Use the Monitor tool for this, not plain Bash `run_in_background` (which only notifies on process exit, and `tail -F` never exits). Register one Monitor call per doc being watched. Re-arm after each Monitor timeout (max 30 min) — and re-run the catch-up call above before each re-arm.

Register yourself as a listener once per doc via `POST /api/listen` (add-only, idempotent — see `agents/coop-api.md`). `<id>` is `$CLAUDE_CODE_SESSION_ID` if set, else a generated fallback. Only a human clears a listener from the hub UI — you never call that endpoint yourself.

**Watching a group of docs:** a doc can be created with a `group` slug (step 2). Use `POST /api/listen-group` + `GET /api/docs?group=<group>` (see `agents/coop-api.md`) to find every doc in the group without already knowing their slugs, then start a per-doc watch (as above) for each. Separately Monitor `tail -n 0 -F $INTERACTIVE_DOCS_DATA/_groups/<group>/events.jsonl` for `{"type": "new_doc", "slug", ...}` (start a new per-doc watch) and `{"type": "archived", "slug", ...}` (stop watching that doc) events.

### 6. React to each comment

A notification line's shape, including its optional fields, is documented in `agents/coop-api.md`. Check in this order: `stop_listening`, `tag_request`, `new_section_title`, `new_item_title`, then normal comment.

**Always pass `agent_id`** (the id you registered with in step 5) on `/api/reply`, `/api/section`, `/api/item` — omitting it means that call's response-time metric is silently never recorded.

- **`stop_listening`:** if its `agent_id` matches yours, stop your `tail -F`/Monitor for that doc. Optionally confirm with a short `POST /api/reply`. Don't re-`POST /api/listen` unless asked again. If it's a different `agent_id`, ignore the line.

- **`tag_request`:** the browser only queued the request — no endpoint applies it to `state.json`. Apply it yourself with a direct edit (section's `tags`/`tags_request_id`, bump `version` — exact fields in `agents/coop-api.md`). If several arrive before you process them, only the latest matters.

- **New top-level section from browser (`new_section_title`):** `POST /api/section` with that title → use the returned `id` as `section_id`, then continue with the normal-comment flow below (the carried `text` is its first comment).

- **New sub-thread from browser (`new_item_title`):** `POST /api/item` under `parent_id: section_id` → use the returned `id`, then continue with the normal-comment flow below. If the line also carries `parent_comment_id`, set `spawned_from_comment_id` on the new item yourself with a direct `state.json` edit (no endpoint field for it — mechanics in `agents/coop-api.md`); skip this if `parent_comment_id` is absent.

- **Normal comment:**
  1. Land it first via `POST /api/comment/land`, so the user's comment appears right away regardless of what you do next.
  2. Decide how to react:
     - **Edit directly** (clear instruction, e.g. "change this to X"): edit that section's `html` directly in `state.json` yourself — no endpoint covers arbitrary `html` rewrites on an existing section (mechanics in `agents/coop-api.md`). Then separately call `POST /api/reply` to confirm.
     - **Discuss** (question, ambiguous, tradeoff): just `POST /api/reply`.
     - `POST /api/reply` can also set `implementation_status`/`awaiting_user_input` in the same call — see `agents/coop-api.md` for the exact fields; can be status-only.

Keep replies short — one or two sentences, or the edit itself speaking for it.

### Other behaviors

See `agents/coop-api.md` for the exact contracts of: the shared note (read it via every notification line's `shared_note` field before replying to anything in a doc — you're never separately notified about it), tasks, why `notes.json` is off-limits, the browser-upload vs. agent-authored-attachment split, archiving, and metrics.

### Direct file fallback (only when no API covers it)

A short list of mechanics that are genuinely direct-file-edit work rather than an HTTP call — exact field names and write mechanics for each are in `agents/coop-api.md`'s "Direct file fallback" section:
- Live notification of new comments (`tail -F` via Monitor, step 5).
- Applying a `tag_request` to a section.
- Editing an existing section's `html`.
- Setting `spawned_from_comment_id` on a freshly created item.
