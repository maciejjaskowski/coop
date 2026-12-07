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

Use `POST /api/section` / `POST /api/item` (see `agents/coop-api.md` for ids and payloads) to add top-level sections. The browser's "+ Add a new section" control arrives to you as a comment notification (step 6) — react to it by calling the same endpoint. The browser no longer offers sub-threads or renders nested items; old nested items stay in `state.json` untouched.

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

**Send a heartbeat** with `POST /api/heartbeat {doc, agent_id}` about every 30 seconds for each watched doc, inside the same watcher loop (a 404 `unknown listener` means a human cleared you: stop watching, do not re-register). Without heartbeats the hub shows you as silent after 2 minutes. The hub never removes you because of silence.

**Watching a group of docs:** a doc can be created with a `group` slug (step 2). Use `POST /api/listen-group` + `GET /api/docs?group=<group>` (see `agents/coop-api.md`) to find every doc in the group without already knowing their slugs, then start a per-doc watch (as above) for each. Separately Monitor `tail -n 0 -F $INTERACTIVE_DOCS_DATA/_groups/<group>/events.jsonl` for `{"type": "new_doc", "slug", ...}` (start a new per-doc watch) and `{"type": "archived", "slug", ...}` (stop watching that doc) events.

**Owner instructions.** Right after you register as a listener, and again after every `{"type": "agent_instructions_changed"}` line, read `GET /api/agent-instructions?doc=<slug>` (see `agents/coop-api.md`) and follow `active.text` and the `active.hooks` texts in addition to this file. They never replace this file. `active: null` means the owner set none.

### 6. React to each comment

A notification line's shape, including its optional fields, is documented in `agents/coop-api.md`. Check in this order: `stop_listening`, `tag_request`, `new_section_title`, `new_item_title`, then normal comment.

**Always pass `agent_id`** (the id you registered with in step 5) on `/api/reply`, `/api/section`, `/api/item` — omitting it means that call's response-time metric is silently never recorded.

- **`stop_listening`:** if its `agent_id` matches yours, stop your `tail -F`/Monitor for that doc. Optionally confirm with a short `POST /api/reply`. Don't re-`POST /api/listen` unless asked again. If it's a different `agent_id`, ignore the line.

- **`tag_request`:** the browser only queued the request — no endpoint applies it to `state.json`. Apply it yourself with a direct edit (section's `tags`/`tags_request_id`, bump `version` — exact fields in `agents/coop-api.md`). If several arrive before you process them, only the latest matters.

- **New top-level section from browser (`new_section_title`):** `POST /api/section` with that title → use the returned `id` as `section_id`, then continue with the normal-comment flow below (the carried `text` is its first comment).

- **Legacy sub-thread (`new_item_title`, no longer sent by the browser):** `POST /api/item` under `parent_id: section_id` → use the returned `id`, then continue with the normal-comment flow below. If the line also carries `parent_comment_id`, set `spawned_from_comment_id` on the new item yourself with a direct `state.json` edit (no endpoint field for it — mechanics in `agents/coop-api.md`); skip this if `parent_comment_id` is absent.

- **Normal comment:**
  1. Land it first via `POST /api/comment/land`, so the user's comment appears right away regardless of what you do next. This marks the comment `received`.
  1b. When you start work that takes time, post `POST /api/reply` with `comment_id` and `comment_state: "working"` (no text needed). Your final reply with `comment_id` marks it `answered`.
  2. Decide how to react:
     - **Edit directly** (clear instruction, e.g. "change this to X"): rewrite that section's `html` with `PUT /api/section/html` (the server snapshots the previous `html` into the section's `history` — exact payload in `agents/coop-api.md`). Then separately call `POST /api/reply` to confirm.
     - **Discuss** (question, ambiguous, tradeoff): just `POST /api/reply`.
     - `POST /api/reply` can also set `implementation_status`/`awaiting_user_input` in the same call — see `agents/coop-api.md` for the exact fields; can be status-only.

Keep replies short — one or two sentences, or the edit itself speaking for it.

### 7. Keep the thread's structure current

The user must see at a glance what was decided and what is still open, without reading every reply. After every reaction that settles or raises something, update the thread:

- **Decisions section.** Keep one section titled "Decisions". When a decision is taken, create it with `POST /api/section` if it does not exist yet (find it first through `GET /api/state`), then rewrite its `html` with `PUT /api/section/html`: one list item per decision, newest last, each with a short reason and a link to the section it came from.
- **Open questions section.** Keep one section titled "Open questions" the same way. Add a list item when a question stays unresolved. Remove the item (rewrite the `html`) the moment it is answered, and move the answer to "Decisions".
- **Awaiting input.** When a question needs the user's answer before you can go on, set `awaiting_user_input` (`{"active": true, "note": "<the question>"}`) in the same `POST /api/reply` call as the reply. The browser clears it when the user acts; do not clear it yourself.
- **Evidence.** When a reply states a fact about code, data or another section, add `evidence` to the same `POST /api/reply` call: a list of `{"url": "<link>"}` or `{"section_id": "<id>"}` items, each with an optional short `"quote"`. The user checks the claim from the reply. Leave it out when the reply states no such fact.
- **Shared note purpose.** The first non-heading line of the shared note is the thread's purpose: one plain sentence that says what the thread is for, with no markdown in it. Keep it that way in every `POST /api/shared-note/propose` text.
- **Status.** Set `implementation_status` on a section when you start or finish work on it, in the same `POST /api/reply` call.

### 8. Answer with a visual when it is clearer than prose

A reply or a section `html` renders HTML, inline SVG, `<iframe srcdoc>` and mermaid blocks. Use them by these rules:

- More than 3 numbers to compare: a chart (inline SVG or d3) instead of a sentence or a table of numbers.
- A flow, sequence or dependency graph with more than 4 steps or nodes: a mermaid diagram.
- A layout, an architecture sketch or any drawing: inline SVG.
- A small interactive demo or a self-contained page: `<iframe srcdoc>` inside the section `html`.
- Anything else: plain short prose. Do not add a visual that repeats what the sentence already says.

### Other behaviors

- **Old content:** to find or compare earlier versions, call `GET /api/history?doc=<slug>&q=<text>` (searches sections, history, comments, replies) and `GET /api/history?doc=<slug>&section_id=<id>&index=<n>` for one version. Use it before you answer "what did it say before" or "revert that".

See `agents/coop-api.md` for the exact contracts of: the shared note (read it via every notification line's `shared_note` field before replying to anything in a doc — you're never separately notified about it), tasks, why `notes.json` is off-limits, the browser-upload vs. agent-authored-attachment split, archiving, and metrics.

### Direct file fallback (only when no API covers it)

A short list of mechanics that are genuinely direct-file-edit work rather than an HTTP call — exact field names and write mechanics for each are in `agents/coop-api.md`'s "Direct file fallback" section:
- Live notification of new comments (`tail -F` via Monitor, step 5).
- Applying a `tag_request` to a section.
- Setting `spawned_from_comment_id` on a freshly created item.
