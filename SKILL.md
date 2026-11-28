---
name: interactive-doc
description: Build an HTML document (d3.js) where the user can leave a comment on any section; comments persist to disk, and Claude Code picks each one up automatically — mid-conversation, tagged with the exact section it belongs to — and either edits the document live or replies in a discussion thread under that section. Use when the user wants an interactive/living document, a report they can annotate, or a design doc they can argue with section-by-section instead of over chat.
---

# Interactive doc

A document where commenting on a section is itself the way the user drives Claude Code's next edit. No copy-pasting feedback back into chat — the comment lands in a file Claude is already watching, tagged with which section it's about, and the page updates itself once Claude reacts.

Every doc this skill creates is a page in one shared, long-lived **hub**, not a one-off server. The hub mechanism lives at `~/interactive-docs/` and serves every doc on the same port, `localhost:7010`. Adding a new doc never means starting a new server or picking a new port — it means adding a new subfolder.

The hub mechanism (code/templates) and each doc's actual content live in two different places. The mechanism — `server.py`, `start-hub.sh`, `index.html`, the `_template/` directory — lives under `~/interactive-docs/`. Every per-doc content file (a specific doc's `doc.html` copy, `state.json`, `comments.jsonl`, `listeners.json`, `read_state.json`) lives under `$INTERACTIVE_DOCS_DATA`, an env var that defaults to `~/interactive-docs-data/<slug>/...` if unset. The paths below use `$INTERACTIVE_DOCS_DATA` for anything that's per-doc content, and the literal `~/interactive-docs/` only for the mechanism itself.

## Architecture

```
~/interactive-docs/            mechanism -- code and templates only
  server.py            one process, one port (7010), started once, left running
  index.html            lists every doc (reads /api/docs) + who's listening to each
  start-hub.sh
  _template/
    doc.html             canonical template, copied per-doc, never edited in place for a doc

$INTERACTIVE_DOCS_DATA/        content -- defaults to ~/interactive-docs-data/
  <slug-1>/
    doc.html             this doc's own template copy
    state.json            this doc's own content + comments/replies ("title" at top level)
    comments.jsonl         this doc's OWN comment stream -- one line per comment, tagged "doc": "<slug>"
    listeners.json          this doc's registered agent_ids, server-owned
    read_state.json          server-owned set of reply ids already viewed (see "Read/unread tracking")
  <slug-2>/
    doc.html
    state.json
    comments.jsonl
    listeners.json
    read_state.json
  ...
```

```
browser (<slug>/doc.html, d3.js)              server.py (stdlib, port 7010)            Claude Code (you)
  GET  /api/state?doc=<slug>          <----  reads <slug>/state.json            <----  edits section .html directly,
  polls every 2.5s                                                                      bumps "version", writes
  POST /api/comment                   ---->  appends to <slug>/comments.jsonl            <slug>/state.json itself
  {doc, section_id, text}                    (tagged with "doc")                   ^
                                                                                   |
                                                                            one tail -F <slug>/comments.jsonl
                                                                            PER thread being watched -- 3 threads
                                                                            watched = 3 separate tail processes,
                                                                            each carrying only that doc's comments
                                              appends to <slug>/state.json's     Claude Code (you)
                                              target .replies, bumps            POST /api/reply (ADR 0028)
                                              "version", server-generates       {doc, section_id, text}
                                              id/ts                             own reply text only
  index.html (browser only)           ---->  POST /api/listeners/clear          Claude Code (you)
  "x" next to a listener's name              {doc, agent_id?}                   POST /api/listen {doc, agent_id}
                                              removes one/all entries                 once per thread watched, add-only
                                              from <slug>/listeners.json              (never calls .../clear)
                                              + appends a stop_listening
                                              control line to comments.jsonl
                                              per entry actually removed
```

Each `<slug>/comments.jsonl` can also carry `{"type": "stop_listening", "agent_id": ...}` control lines alongside normal comments — the server appends one when the hub's UI clears a listener, consumed by Claude the same way (via the same `tail -F`) but reacted to differently (see step 6).

Each `<slug>/comments.jsonl` flows one way: browser writes, Claude reads. Each `<slug>/state.json` flows the other way: Claude writes, that doc's page reads. Each `<slug>/listeners.json` is server-owned: Claude only ever adds itself via `POST /api/listen`; only the hub's own browser UI can remove an entry, via `POST /api/listeners/clear` (not documented further here — Claude never calls it). `server.py` is a dumb relay — it holds no state in memory, so restarting it loses nothing. `GET /<slug>/doc.html` is served **live** from the hub's single shared `_template/doc.html` (not a per-doc copy) — see "Known limitations" below for the superseded per-doc-copy design and the `template_version` tag that replaces it as the drift signal.

## Source of truth: the code, not this file

What a document can actually do — which `state.json` fields render into what, how items/tabs/d3 work, what `runScripts()` does — is decided entirely by `_template/doc.html`'s own JS and its comments (for a document you're editing that already exists, its own copy of `doc.html` instead). Before filling in anything beyond a single flat prose section, open the target `doc.html` and read the rendering function for the shape you need (`itemHtml`, `sectionHtml`/`tabPaneHtml`/`sectionTabBar`, `implementationMeta`, `runScripts`) rather than trusting a paragraph below to still match it.

Every `doc.html` (canonical and per-doc copies) carries a one-line version marker near the top: `<!-- interactive-doc template version: N (date) -->`.

**Concrete discovery procedure** — do this, don't just keep it in mind, every time you're about to write or edit a specific doc's `state.json` for anything beyond a single flat prose section, and every time you're reacting to a comment on a doc you haven't touched yet this conversation:
```bash
awk '/^\/\//{buf = buf $0 "\n"; next} /^function |^const DISCUSSION_STATUS|^const IMPLEMENTATION_STATUS/{print buf $0; print "---"; buf=""; next} {buf=""}' <doc-folder>/doc.html
```
This prints every function/const `doc.html` defines **together with its explanatory comment** (the comment block directly above it, including any "when to reach for this" guidance) — not just a name and line number. Skim the whole thing once; it's short. This is how you find out what *this specific doc* supports — a doc copied before a given fix landed won't have it (check the version marker first), and a doc copied after a future change might support something this skill file hasn't been told about yet either.

Each line in a doc's `comments.jsonl` (a normal comment, a reply landing, `tag_request`, `stop_listening`) may also carry a `template_version` field — the version marker's number at the moment that line was appended. Keep track of the highest `template_version` you've seen in a given conversation. If a newly arrived line's `template_version` is higher than that, your understanding of the protocol may be stale (a template change landed after you last checked) — re-run the discovery procedure above against that doc before reacting to anything else in that line.

## When to use this vs. a plain report

Use `interactive-doc` when the user will iterate on the document with you in the same sitting (a design doc to argue over section by section, a plan they want to redline, a proposal with open questions per section). For a one-shot report nobody will comment on, just write a static HTML file instead — this skill's polling loop is unneeded ceremony for that case.

## Build it

### 1. Make sure the hub is running

```bash
~/interactive-docs/start-hub.sh
```

Safe to run every time — it's a no-op if the hub is already up (checks `~/interactive-docs/hub.pid`). Only needed again after a reboot or if the process died.

### 2. Pick a slug and create its folder

```bash
mkdir -p $INTERACTIVE_DOCS_DATA/<slug>
cp ~/interactive-docs/_template/state.json $INTERACTIVE_DOCS_DATA/<slug>/
```
No need to copy `doc.html` — `GET /<slug>/doc.html` serves it live from `_template/doc.html`, substituting this slug's own title/slug per request.

The slug is also the URL path (`http://127.0.0.1:7010/<slug>/doc.html`) — kebab-case, stable, and must not be `api` or `index.html` (reserved by the server).

The user can also skip this step entirely: the hub's landing page (`http://127.0.0.1:7010/`) has a "new thread" field that does the same mkdir-and-copy server-side via `POST /api/docs`, handy when they want to start writing before any Claude Code session is watching yet.

The landing page (and `/archive`) list docs by most-recent activity first, not alphabetically — whichever of a doc's `state.json` or `comments.jsonl` was touched more recently wins, so a thread either side just edited or commented on floats to the top.

### 3. Fill in content

- `doc.html` needs no edits — `{{DOC_TITLE}}`/`{{DOC_SLUG}}` are substituted live by `GET /<slug>/doc.html` from the folder name and `state.json`'s own `title`.
- The template's `state.json` ships with a standard `artifacts` section (id `artifacts`, title "Artifacts") alongside the example section — always keep it in new docs; this is where you list files/reports produced while working the doc, so leave its id and title as-is and only add to it. Existing docs created before this (template version < 5) do NOT get this section retrofitted automatically — only add it to an existing doc if the user asks for that doc specifically.
- In `state.json`, replace `{{DOC_TITLE}}` at the top (shown on the hub's index page) and the example section with the real ones. The base case, a flat prose section:
  ```json
  {"id": "kebab-case-id", "title": "Human title", "html": "<p>...</p>", "comments": [], "replies": []}
  ```
  **Section ids are the whole addressing scheme within a doc.** Pick stable, meaningful kebab-case ids (`architecture-overview`, not `section-1`) — a comment only ever carries `section_id`, so this id is how you know what it's about. Keep `comments` and `replies` as empty arrays at creation time; both fill up at runtime, never pre-populate them.

  The `items` array isn't only something you fill in up front — the browser itself can create a new item directly, as a "sub-thread" nested under any section/item/pane, without the user asking you in chat first. Read `newSubthreadForm()` and `submitNewSubthread()` in `doc.html` for how that control posts to `/api/comment`; step 6 below covers how you react to it.

  The browser can also create a whole new **top-level section** directly, via the "+ Add a new section" control below the section list — not nested under anything, unlike a sub-thread. Read `newSectionForm()` and `submitNewSection()` in `doc.html` (template version ≥ 5) for how that posts to `/api/comment` with `new_section_title` instead of `new_item_title`; step 6 below covers how you react to it. A doc copied before version 5 doesn't have this control unless you deliberately re-copy-and-patch it (see "Known limitations").


### 4. Open it

```bash
xdg-open http://127.0.0.1:7010/<slug>/doc.html   # open on macOS, start on Windows
```
If `xdg-open` fails (common on a headless box — no browser installed), report the URL to the user instead; they open it on their own machine if this session is remote. The hub's landing page, `http://127.0.0.1:7010/`, lists every doc that exists so far.

### 5. Watch for comments — in real time, not by polling yourself

Each thread has its **own** comments file now. Watching N threads means N separate `tail -F` processes — there is no shared watcher that covers every doc:

```bash
tail -n 0 -F $INTERACTIVE_DOCS_DATA/<slug>/comments.jsonl
```
(`-n 0` skips lines already there, so only genuinely new comments notify you.) **Use the Monitor tool for this, not plain Bash `run_in_background`.** A `run_in_background` task only notifies on process *exit*, and `tail -F` never exits — so new lines land in the file but you are never told, and you only find them by manually re-reading it later. Monitor treats each stdout line as its own notification, which is what a live `tail -F` needs. Register a separate Monitor call once per thread you want to watch — watching 3 threads means 3 separate Monitor calls, one per `<slug>`. A Monitor expires after its timeout (max 30 minutes) — re-arm it (same command) when it does, for as long as you're still watching that thread.

**Catch up before every `tail -n 0 -F` call (ADR 0029), with no exception for "this is the first time":** `-n 0` only shows lines appended *after* the tail process starts — it silently skips everything already in the file at that moment. The very first time you start watching a doc, that's fine (there's nothing to miss yet). But every re-arm after a Monitor expiry (or any other interruption) is a real gap: a comment appended while no `tail -F` was running for that doc is skipped by `-n 0` on both the old process (already dead) and the new one (just starting) — gone, with no error. So before *every* `tail -n 0 -F $INTERACTIVE_DOCS_DATA/<slug>/comments.jsonl`, first/re-arm alike, call:

```bash
curl -s "http://127.0.0.1:7010/api/comments?doc=<slug>&since_id=<id>"
```
`<id>` is the id of the last comment/control-line you've already landed into that doc's `state.json` — omit `since_id` entirely if you have none yet (brand-new doc, or a fresh session with no memory of it). Land whatever comes back, in order, through the same step-6 reaction logic below, exactly as if each had just arrived live — then start `tail -n 0 -F` for what's next. This is a single rule, not "first time" vs "re-arm": it's a genuine catch-up when something was missed, and a no-op (empty array back) when nothing was, so it doesn't change today's behavior in the common case.

If the id you remember turns out to be stale (wrong doc, or the file was reset), the endpoint 404s: `{"error": "unknown since_id", "first_id": ..., "last_id": ...}`, naming the actual range of ids currently in that doc's `comments.jsonl`. Don't silently treat this as "nothing new" — surface it (e.g. mention it in chat, or fall back to omitting `since_id` to re-sync from the start of the file) rather than quietly moving on as if the catch-up succeeded.

Before (or right after) starting to watch a thread, register yourself as a listener on it, once:

```bash
echo $CLAUDE_CODE_SESSION_ID
```
If that's set, use it as `agent_id`. If it's unset, generate a fresh id yourself (e.g. a random hex string) and use that instead. Then call:
```bash
curl -s -X POST http://127.0.0.1:7010/api/listen \
  -H "Content-Type: application/json" \
  -d '{"doc": "<slug>", "agent_id": "<id>"}'
```
This is add-only and idempotent — calling it again with the same `agent_id` is a safe no-op. It persists until a human clears it from the hub's landing page; you never call the corresponding clear endpoint yourself.

### 6. React to each comment

**Posting your own reply (`POST /api/reply`, ADR 0028):** every place below that says "append a reply"/"post a reply" means calling `POST /api/reply {doc, section_id, text, agent_id}` → `{ok: true, id}`, not a direct `state.json` edit. The endpoint finds the target node by `section_id` (recursively through `items`/`tabs`), appends `{id, text, ts}` to its `replies` array, bumps the doc's top-level `version` by 1, and writes `state.json` itself — `id`/`ts` are always server-generated, never supplied by the caller. This covers only the agent's own reply text; landing someone else's comment into a `comments` array (step 2 below) and editing a section's `html`/tags directly are unchanged, still direct file edits. Always pass `agent_id` (the same `$CLAUDE_CODE_SESSION_ID`/fallback id you registered with in step 5) — omitting it means your own response-time metrics for this call are silently never recorded (ADR 0031). The same applies to `POST /api/section` and `POST /api/item` below.

When a notification arrives, it is one JSON line: `{"id", "doc", "section_id", "text", "ts"}` — or, when it came from the browser's "+ Start a new sub-thread" control, that same shape plus a `new_item_title` field and, when the sub-thread was started from a specific comment rather than blank, a `parent_comment_id` field too, or, when it came from "+ Add a new section", that same shape plus a `new_section_title` field (and `section_id` set to the sentinel `"__doc__"`, meaningless here). Check in this order: `stop_listening` control line FIRST, then `tag_request`, then `new_section_title`, then `new_item_title`, then the normal flow below.

**Listener cleared from the hub UI (`"type": "stop_listening"` present):**

1. Compare the line's `agent_id` to your own `$CLAUDE_CODE_SESSION_ID` (the same identity you registered with in step 5). If it does NOT match, this notification is for a different agent — ignore the line entirely, don't post anything, don't stop anything.
2. If it matches: stop the `tail -F <slug>/comments.jsonl` process you started for this thread (kill it / stop the Monitor for just this thread, not any other threads you're watching).
3. Call `POST /api/reply {doc, section_id: <sections[0]'s id>, text: "Stopped listening to this thread — I was asked to via the hub UI.", agent_id}` — `sections[0]` specifically, regardless of its id, since this isn't about any particular section's content.
4. Do not call `POST /api/listen` again for this thread afterward unless the user/chat explicitly asks you to watch it again.

**Tag change requested from the hub UI (`"type": "tag_request"` present):**

1. Open `<doc>/state.json`. Find the top-level section by `section_id` (tags are section-level only, never on items/tabs).
2. Set that section's `tags` field to the request's `tags` array (full replace, not merge), and set a field `tags_request_id` on that section to the request's `id` — this is how the browser's own optimistic UI knows this specific request was applied (it compares against the id it sent).
3. Bump the doc's top-level `version` by 1 and write state.json back. No `comments`/`replies` entry needed — this is a silent control line, not a visible comment, same tier as `stop_listening`.
4. If several `tag_request` lines for the same section arrive before you process them, just apply the latest one you see (each one fully replaces `tags` and `tags_request_id`) — no need to process them one at a time.

**Browser-created new top-level section (`new_section_title` present):**

1. Call `POST /api/section {doc, title: new_section_title, agent_id}` (ADR 0030) → `{ok: true, id}`. The server slugifies `new_section_title` into a kebab-case id, dedupes it against **every** id anywhere in that doc's `state.json` (top-level sections and every nested `items`/`tabs`, recursively, not just siblings) by appending `-2`, `-3`, etc. until unique document-wide, and appends a new **top-level** `{id, title: new_section_title, html: "", comments: [], replies: []}` to the doc's `sections` array — you no longer slugify, de-dupe, or edit `state.json` by hand for this.
2. Continue with the normal procedure below (steps 2-5) using the returned `id` as `section_id` — treat this freshly-created section exactly like any other section being reacted to for the first time, the carried `text` is its first comment.

**Browser-created sub-thread (`new_item_title` present):**

1. Call `POST /api/item {doc, parent_id: section_id, title: new_item_title, agent_id}` (ADR 0030) → `{ok: true, id}`, where `parent_id` is the `section_id` already carried on the notification line. `parent_id` can be any existing section or item id anywhere in the doc — the server resolves it recursively (the parent can itself be an item someone nested earlier, at any depth, no need to locate it by hand first), slugifies/dedupes `new_item_title` document-wide the same way as the section case above, and appends `{id, title: new_item_title, html: "", comments: [], replies: []}` to the parent's `items` array (initializing it to `[]` first if it didn't have one) — you no longer edit `state.json` by hand for this either.
2. `/api/item` only accepts `{doc, parent_id, title, html}` (ADR 0030) — it doesn't carry a `spawned_from_comment_id` field. If the notification line also carries a `parent_comment_id` field, add it yourself with one small, separate direct edit: open `$INTERACTIVE_DOCS_DATA/<doc>/state.json`, find the item you just created (by the `id` the endpoint returned), set `spawned_from_comment_id: parent_comment_id` on it, bump the doc's top-level `version` by 1 again, and write `state.json` back. This is what makes `doc.html` render its "↩ from comment" backlink badge. Skip this step entirely when `parent_comment_id` is absent or empty (an unanchored sub-thread).
3. Continue with the normal procedure below (steps 2-5) using the returned `id` as `section_id` — treat this freshly-created item exactly like any other item being reacted to for the first time, the carried `text` is its first comment.

**Normal comment (no `new_item_title`):**

0. Read `$INTERACTIVE_DOCS_DATA/<doc>/listeners.json`. If it lists any `agent_id` other than your own `$CLAUDE_CODE_SESSION_ID` (or the fallback id you generated), note it — you'll mention it in step 4's reply, one short clause (e.g. "— heads up, agent `<id>` is also listed as listening here"). This is informational only: never block or change your reaction because of it.
1. Open `$INTERACTIVE_DOCS_DATA/<doc>/state.json` (the `doc` field tells you which subfolder). Find the object with that `section_id` — check top-level sections first, then each section's `items`/`tabs` if it has them. If you haven't already read *this specific doc's* `doc.html` this conversation, run the discovery `grep` from "Source of truth" above first — don't assume it matches whatever shape you last worked with in a different doc.
2. **Before thinking about how to react at all**, append the comment itself to that section's `comments` array, bump the doc's top-level `"version"` by 1, and write `<doc>/state.json` back out immediately — its own write, separate from the reply/edit write below. This is what makes the comment visibly show up in the thread within one poll cycle (≤2.5s) instead of only appearing once you've finished deciding and drafting a reply, which can take much longer — the user should see their own comment land right away, independent of how long you take to respond to it.
3. Now decide how to react: **edit directly** when the comment is an instruction with a clear target ("change this to X", "drop this paragraph", "the numbers are wrong, it's actually Y") — rewrite that section's `html`, bump the doc's top-level `"version"` by 1, and write `<doc>/state.json` back out with the edited `html`; then separately call `POST /api/reply {doc, section_id, text: "Done — updated the accuracy numbers.", agent_id}` to confirm — two operations, not one combined write, since the endpoint only covers `replies` (ADR 0028). **Discuss** when the comment is a question, is ambiguous, or proposes something with a real tradeoff — just call `POST /api/reply` with an answer or a question back, and leave `html` alone until the thread resolves. **Always run `date` (not an estimate)** if you need a timestamp for anything else in this step — `POST /api/reply` generates the reply's own `ts` itself, you never supply one.
4. If step 3 edited `html`, that's its own write (bump `"version"` by 1, write `<doc>/state.json`) — the only signal that doc's poll loop checks for the edit, forgetting it means your edit never appears. If step 3 posted a reply, `POST /api/reply` already bumped `"version"` and wrote `state.json` itself — nothing further to do for that part. Other docs' `version` fields are untouched either way.
5. The browser re-renders only the sections whose content actually changed on each poll, via d3's keyed join — untouched sections, including anything the user is mid-typing into another section's comment box, are left alone. At least two writes per comment (step 2's comment-landing write, then step 3/4's `html` write and/or `POST /api/reply` call) is expected and fine — it's exactly what makes the comment itself appear fast while still letting you take your time on the actual reply.

Keep replies short — this is a comment thread, not a chat transcript. One or two sentences, or the edit itself speaking for it.

### Archiving a thread

The hub's landing page (`http://127.0.0.1:7010/`) has an "Archive" button on every doc row, and an "Archived threads →" link to `http://127.0.0.1:7010/archive`. Archiving a doc just creates an empty `<slug>/.archived` marker file via `POST /api/docs/archive {doc, archived: true}` — it never touches that doc's `state.json` or `comments.jsonl`, so the doc page itself (and commenting on it) keeps working identically; archiving only removes it from the default `/api/docs` listing (and therefore from the hub's main page) while keeping it visible on `/archive`. Unarchive is the same endpoint with `archived: false`. This is a browser-driven action end to end — Claude Code never needs to call `/api/docs/archive` itself unless the user explicitly asks in chat to archive/unarchive a specific thread.

### Read/unread tracking

Fully server-side, no login and no button — viewing a doc page IS marking it read. Every `GET /api/state?doc=<slug>` call (i.e. every poll the page already does every 2.5s) reports `_unread_reply_ids`: the ids of replies that were still unread just before that call, then immediately records every reply id currently in the doc into `<slug>/read_state.json` as read. The template highlights those freshly-reported ids with a one-time "NEW" badge on the matching reply bubble. `GET /api/docs` exposes a `has_unread` boolean per doc (any reply id not yet in that doc's `read_state.json`) — the hub's landing page shows a red dot next to a doc's title when true. This only tracks `replies` (Claude's own messages, each has an `id` generated server-side by `POST /api/reply` — see step 6); a silent `html` edit with no accompanying reply has no id of its own and isn't tracked. A doc's own `doc.html` must be at template version ≥ 6 to render the "NEW" badge at all — an older copy still gets correct `has_unread`/server-side tracking (that part lives entirely in `server.py`), just without the in-page highlight. Version ≥ 7 is needed for the badge to actually *clear* once the server marks it read, without a manual page reload: `render()`'s per-section cache key folds in the current unread-id set (`datumKey()`), not just the section data, because the data itself doesn't change between "just reported as unread" and "now marked read" — only the hidden unread-set does. A doc copied at version 6 shows the NEW badge correctly but it sticks until the page is reloaded or something else about that section changes.

`commentBlock()` renders `comments` and `replies` merged and sorted by `ts` into one chronological thread (version ≥ 8) — earlier versions rendered all `comments` then all `replies` as two separate groups, which reads fine on a thread with one exchange but looks "broken" (your messages all on top, replies all below) once a thread has several back-and-forth rounds. Re-copy any doc still below version 8 if that's reported.

### Markdown and mermaid in comments/replies (version ≥ 9)

A comment or reply's `text` is rendered through `marked.js`, not inserted as plain text — write actual markdown in a reply (headings, lists, tables, bold, inline code, links) instead of typing it out and hoping it reads fine as a wall of text. A fenced ` ```mermaid ` code block in a reply's `text` renders as an actual diagram (`renderMermaid()`, mirrors `runScripts()` — same container-wide re-scan on every render, with a `data-mermaid-done` guard against re-processing an already-rendered one). d3.js in a reply needed no new mechanism: `runScripts()` already executes every `<script>` found anywhere in a section's rendered container, comment/reply bubbles included, so the same discipline documented at `runScripts()` for a section's own `.html` (globally-unique container id, code wrapped in an IIFE) is all a reply needs too. A doc below version 9 shows a reply's markdown/mermaid source as raw literal text (` ** `, ` ```mermaid ` fences and all) instead of rendering it — re-copy if that's reported.

### Groups — watching many threads as one unit

A doc can optionally belong to a **group**, a free-form slug set at creation time (`POST /api/docs {title, group}`, or the "Group (optional)…" field next to "New thread" on the hub's landing page). A group is purely a label on membership — it changes nothing about how an individual doc's own `comments.jsonl`/`state.json`/`listeners.json` work; you still `tail -F` and `POST /api/listen` per doc exactly as in step 5. What a group buys you is a second, cheaper stream for the *structural* events ("a new thread appeared in this group", "a thread in this group was archived") instead of needing to already know about a doc before you can watch it.

```
$INTERACTIVE_DOCS_DATA/_groups/<group>/
  events.jsonl     one line per structural change: {"type": "new_doc", "slug", "title", "group", "id", "ts"}
                                                  or {"type": "archived", "slug", "group", "id", "ts"}
  listeners.json   same shape/purpose as a doc's own listeners.json, server-owned
```

To watch a group: register once (add-only, idempotent, same `agent_id` discipline as step 5) —
```bash
curl -s -X POST http://127.0.0.1:7010/api/listen-group \
  -H "Content-Type: application/json" \
  -d '{"group": "<group>", "agent_id": "<id>"}'
```
— then fetch the current membership (`GET /api/docs?group=<group>` filters to that group and still includes `"group"` on each returned doc), start a per-doc `tail -F`/`POST /api/listen` for each one exactly as step 5 describes, and separately Monitor `tail -n 0 -F $INTERACTIVE_DOCS_DATA/_groups/<group>/events.jsonl` for future membership changes. On a `new_doc` event: start a new per-doc watch (step 5) for that `slug`. On an `archived` event: stop the per-doc watch for that `slug` (same as the `stop_listening` reaction in step 6, just triggered by group membership instead of a direct per-doc clear) — the `archived` event only fires on archiving, not unarchiving, since an unarchived doc was never announced as gone in the first place. `POST /api/listeners/clear` (the per-doc listener-clear button) is unrelated and unchanged by groups — that stays a separate, later topic.

A doc created without a `group` has `"group": null` everywhere this shows up (`state.json`, `/api/docs` entries, `/archive`'s listing) — nothing about ungrouped docs changes.

A group can also exist with zero docs in it, created via `POST /api/groups {group}` (idempotent — same no-op-if-it-exists semantics as everything else here) rather than only coming into being implicitly the first time a doc is created into it. `GET /api/groups` lists every known group slug (every `_groups/<group>/` dir, whether it got there via a doc or via this endpoint directly) — this is what the hub's landing page uses to show an empty group's own heading (with its own "+ Add thread" button) in its "Group view", instead of a group only appearing once it already has a member.

### 7. Shut down

Individual docs are never "shut down" — they're just files; leave them in the hub. Only stop the hub server itself if the user is done with every doc in it for the session:

```bash
kill "$(cat ~/interactive-docs/hub.pid)"
```
and stop the shared `tail -F`/Monitor. `<slug>/doc.html` still opens from disk and renders the last `state.json` even with the hub down, just without live updates or the ability to comment further. Restart later with `~/interactive-docs/start-hub.sh` — nothing about existing docs needs to change.

## Known limitations (acceptable, don't over-engineer around them)

- Single user, localhost only, no auth — `server.py` binds to `127.0.0.1` on purpose. Do not expose this to a network.
- No edit history/undo beyond what's visible in `comments`/`replies` — if a user wants to revert, they say so in a comment like any other change.
- `version` is per-doc, not per-section, so every poll re-checks that doc's every section's JSON — fine at the scale of one doc a human is reading, not a reason to add per-section versioning unless a single doc grows to hundreds of sections.
- ~~Each doc keeps its own copy of `doc.html`~~ — superseded: `GET /<slug>/doc.html` now serves `_template/doc.html` live, substituting that doc's own title/slug per request, so a fix or feature lands for every doc immediately. Check a doc's `comments.jsonl` for the `template_version` tagged onto each appended line (see "Source of truth" above) to notice when the template has changed since you last checked it.
