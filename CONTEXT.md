# Interactive Doc Hub

A single-user tool where an owner and Claude Code agents collaborate on
structured documents through comments, replies, and live-rendered content.

## Language

### Core entities

**Doc / Thread**:
A single document hosted by the hub, backed by its own `state.json`,
`comments.jsonl`, `listeners.json`, and `doc.html`, addressed by a slug. Also
called a "thread" from the owner's perspective (the UI for the discussion
between owner and agent).
_Avoid_: Conversation (ambiguous with a section's comment thread), page.

**Section**:
A top-level, independently-addressable unit of a doc's content. A section is
its own conversation with the agent and carries its own comments, replies,
tags, and status.
_Avoid_: Topic, block.

**Item** _(removed in rework — see `agents/prd.md` §4.2.1)_:
A nested unit inside a section (or inside another item), at any depth, used
when a section is really a list of discrete things (options, risks,
candidates) that each deserve their own comment thread. Items share the
section's stable-id addressing scheme and can themselves be commented on.
Kept here as a historical definition; `agents/ui-inventory.md` documents the
current (pre-rework) implementation being retired.
_Avoid_: Sub-section, node.

**Tab** _(removed in rework — see `agents/prd.md` §4.2.1)_:
One of a section's mutually-exclusive view panes (e.g. Design /
Implementation / Review), for a design -> implementation -> review workflow
the user keeps revisiting past the initial draft. Only one tab is active at a
time per section (tracked per-section, so switching one section's tab never
affects another's), and tabs don't nest. Kept here as a historical
definition; `agents/ui-inventory.md` documents the current (pre-rework)
implementation being retired.
_Avoid_: Pane (a candidate name rejected in favor of "Tab"), sub-section.

**Subthread** _(removed in rework — see `agents/prd.md` §4.2.1; the browser no longer renders nested items or offers this action, old ones stay in `state.json` hidden)_:
A nested item (own `items`-array entry, own comment thread), behaving like
any other conversation. It can be started blank, or in response to a
specific comment — when started that way, it carries that comment's
server-assigned id in `spawned_from_comment_id`. `doc.html` never sets this
field itself (only SKILL.md's subthread-creation instructions do, when the
browser's request carries a `parent_comment_id`); it only renders a small
"↩ from comment" backlink badge next to the item's title when the field is
present, without resolving/showing the original comment's text, so the
reader can tell the item didn't start from a blank slate. Kept here as a
historical definition; `agents/ui-inventory.md` documents the current
(pre-rework) implementation being retired.
_Avoid_: Nested comment, reply chain.

**Id**:
The stable, meaningful, kebab-case identifier (e.g. `architecture-overview`)
assigned to a section/item/tab at creation. It is the sole way a comment or
reply references "what part of the document" — never a position/array index
— and is unique document-wide, not just among siblings.
_Avoid_: Slug (reserved for the doc-level identifier), index, key.

**Slug**:
The stable identifier for a doc itself (as opposed to a section/item inside
it), used in URLs and API calls (`doc=<slug>`) and as its data subdirectory
name.
_Avoid_: Id (reserved for section/item addressing), name.

### Comments and replies

**Comment**:
A message the browser (owner) submits against a section/item, appended to
that target's `comments` array. Lands in `state.json` immediately, ahead of
any reaction.
_Avoid_: Message, post.

**Reply**:
The agent's response to a comment, appended to a target's `replies` array in
the second write of the two-write protocol. Carries its own id so it can be
tracked as read/unread.
_Avoid_: Response, answer.

**Thinking reply**:
A **Reply** with `kind` `"thinking"` (ADR 0047): the model's own reasoning for a turn, posted before its answer and shown collapsed.
_Avoid_: Reasoning comment.

**Updated dot**:
The small red dot in a collapsed section's heading. It means the agent changed the
section (its html or a reply) after the owner last saw it open. The section stays
collapsed; opening it clears the dot. Not the same as an unread reply (the NEW badge
and the contents dot), which the server clears once the owner views the thread.
_Avoid_: Unread dot, badge.

**Evidence**:
The optional list on a **Reply** (`evidence`: `{url?, section_id?, quote?}` items) with which
the agent lets the owner check a stated fact. A link opens the page; a section id opens that
section inside the app. Shown under the reply body. A reply without it looks as before.
No size cap; link or section is inferred from the item, not stored (owner decision 2026-12-06, ADR 0055).
_Avoid_: Source, citation, reference.

**Change marker**:
The "updated Xm ago" badge on a section whose html the agent rewrote after the owner last
opened its diff, and the same "updated" chip in the contents list. One click shows the word
diff from the previous **Version** to the current one and clears the marker. Kept per browser
in `localStorage`, not on the hub (owner decision 2026-12-06, ADR 0055). Only opening the diff clears it, not scrolling. A browser that sees a section for the first time takes it as viewed. Not the **Updated dot** (that one is about a collapsed
section) and not the NEW badge (that one is about a reply).
_Avoid_: Changed badge, modified flag.

**Resolved section**:
A top-level section that the owner marked Resolved with an explicit action (stored in
`state.json` as `resolved` and `resolved_ts`; ADR 0053). General, Artifacts and the shared note can never be
Resolved. "Hide outdated" collapses the Resolved sections. An agent reply in a Resolved
section reopens it (`resolved` becomes false) and the section shows the updated dot.
_Avoid_: Outdated section (the old heuristic name).

**Fold (a reply)**:
Hiding a saved comment's or reply's text and leaving its header. Kept per thread in
the browser. Not the same as collapsing a section.
_Avoid_: Collapse (for replies).

**Auto-open on new reply**:
A browser-wide preference: a collapsed section opens when the agent changes it,
instead of showing the updated dot.

**Two-write protocol**:
The rule that reacting to a comment is always two separate writes to
`state.json`: first append the comment and bump `version` (so it lands within
one poll cycle), then separately decide how to react (edit content and/or
append a reply) and bump `version` again.
_Avoid_: Reaction pipeline.

**Control line**:
A line appended to `comments.jsonl` that isn't a plain comment but signals an
event the agent must react to, e.g. `tag_request` or `stop_listening`.
_Avoid_: Event (reserved for group-level `events.jsonl` entries), system message.

**Hand-over**:
The owner's request, as a **Control line** (`hand_over_request`), that one
**Listener** refreshes the shared note as a proposal and answers
(`hand_over_answer`), so a fresh **Agent** can take over the **Thread**. It is
pending, done or timed out. The old listener is cleared only after the owner
accepts or skips the proposed note (ADR 0056).
_Avoid_: Transfer, migration.

**Optimistic (pending) echo**:
The browser's own immediate rendering of a just-submitted comment or tag
edit, before the server confirms it. A comment shows "sending…", then "not
sent, will retry" (red) or "sent, waiting for the agent to read it" (amber)
once the server confirmed the POST; a tag edit shows "saving…". Comments not
yet confirmed are kept in the **Outbox** (browser `localStorage`). Cleared
once the real entry with the matching client-supplied id appears in
`state.json`.
_Avoid_: Local echo, optimistic update (generic terms — use this project's
specific name when discussing this mechanism).

**Outbox**:
The browser `localStorage` list, per doc, of comments the hub has not yet
confirmed. It survives reload and tab close, and is retried until the hub
confirms each comment.
_Avoid_: Queue, draft (a **Draft** is text not yet sent).

**Sensitive mode**:
The hub-level env var `INTERACTIVE_DOCS_SENSITIVE`, read at hub start
(default `1` = on, `0` = off). The page gets it as `SENSITIVE_MODE`. While it is
on, the browser keeps **Drafts** and the **Outbox** in memory only (no
`localStorage`, ADR 0052); while it is off they are kept in `localStorage`.
It also controls HTTP caching. There is no per-doc or browser toggle.
_Avoid_: Private mode (until the owner fixes one name).

**Draft**:
The text typed in one comment box and not yet sent. The browser keeps it in
`localStorage`, per doc and per section, so it survives reload and tab close.
It is deleted when the user clears the box or when the hub confirms the
comment made from it. A Draft is not a comment: it is never shown as sent and
it is never in the **Outbox**. After a reload, a Draft whose text equals an
unsent Outbox entry of the same section is not put back in the box. In **Sensitive mode** it is not stored at all.
_Avoid_: Unsent comment (that is an Outbox entry), saved comment.

**Send status**:
The state of one pending comment in the Outbox: `sending` (request in
flight), `failed` (request failed or timed out, retry is scheduled) or
`sent` (the hub confirmed the POST; waiting for the agent to read it). A
`sent` entry has no time limit: it stays `sent` until it lands in `state.json`.
_Avoid_: Delivery state.

**Agent state**:
The progress of the agent on one landed comment, reported by the agent
through agent events: `received` (comment landed), `working` or `answered`.
Only moves forward. Shown on the comment as "agent received", "agent
working" or "answered". It is a different concept from **Send status**: Send
status is browser-side and ends when the hub confirms the POST; Agent state
starts after that.
_Avoid_: Comment status, delivery state.

**Silent agent**:
A listener whose last heartbeat is older than the silence timeout. Shown grey
as "silent for N min", and its in-progress marks read "agent silent for N min".
The hub never removes a silent listener; a new heartbeat makes it live again.
_Avoid_: Dead agent, offline agent.

**UI language**:
The language of the UI chrome and of locale-dependent display such as the
comment time. Read from `localStorage["interactive-doc-lang"]`, then the
browser language, then English. Does not translate comment text.
Supported: `pl` and `en`.
_Avoid_: Locale (use only for the code-level Intl argument), lang.

**Language switcher**:
The control with one button per **UI language** (`pl`, `en`) (`#language-switcher`). It sits in the doc page header and,
on the list page only, in the settings panel behind the gear button (`#settings-toggle`). The archive and not-found pages
have none. The choice is one global setting: a click writes it to `localStorage["interactive-doc-lang"]` and redraws the
page without a reload (ADR 0054).
_Avoid_: Language picker, locale toggle.

**Message catalog**:
The set of keys and texts of one UI language (`MESSAGE_CATALOGS` in
`_template/doc.html`; for the list, archive and not-found pages and the starter
sections of a new doc, `_template/messages/<language>.json`, which the hub
inlines into those pages as `MESSAGE_CATALOGS`). `t(key, params)` returns the text in the UI language,
or the English text when the UI language lacks the key. English is the base
language. Plural texts use `Intl.PluralRules` categories. Guard tests fail when
the catalogs differ in keys or when `_template/doc.html` holds a user-visible
literal outside them (ADR 0054).
_Avoid_: Translation file, locale file, strings.

**Shared script**:
A script under `/_template/` (for example `page-messages.js`, `escape-html.js`, `vendor/purify.min.js`) that the loader script in the head of index, archive or doc adds before the **page main script** runs.
_Avoid_: Common script, library script.

**Page main script**:
The script of one page, kept in a `text/plain` block (`#page-main-script`) and run by `runPageMainScript` only after every **shared script** has loaded in order.
_Avoid_: Inline script, app script.

**Loader banner**:
The `role="alert"` bar (`#shared-script-error`) at the top of a page when a **shared script** fails to load: a translated message and a Reload button. The **page main script** does not run then.
_Avoid_: Error toast, offline banner (that is a different bar).

**Comment time**:
The short local-time form of a comment's or reply's `ts` in its bubble
("14:32", "yesterday 14:32", "Mar 1 14:32"), in the UI language; the full ISO
`ts` is in the tooltip.
_Avoid_: Timestamp (that is the raw ISO `ts` field), date.

### Status and labeling

**Agreement status**:
One of two independent status indicators on a section/item: whether the
owner and the agent currently agree, are pushing back, or have rejected the
idea.
_Avoid_: Discussion status.

**Work status**:
The other of the two independent status indicators, set only by the agent
(never the owner): whether the actual work behind a section/item is not
started, queued, in progress, or finished.
_Avoid_: Task status, progress.

**Tag**:
A free-text label on a top-level section (e.g. "done," "waiting for reply"),
added or removed by the owner or the agent. The owner's `POST /api/tags`
only queues a request; the agent is the one that actually writes the change
to `state.json`. Renders alongside agreement/work status but must stay
visually distinct from them; the hub's home page counts sections per tag.
_Avoid_: Label (used informally but "tag" is the system's own term), status
(tags are not the two status indicators above).

**Action**:
A predefined `{id, label, text}` button that posts `text` as an ordinary
comment when clicked, saving retyping of common responses ("Looks good.").
Resolved via a three-scope merge (template, group, doc), later scopes
winning on id collision.
_Avoid_: Quick reply (used in the PRD informally — "action" is the
implementation's own term), button, shortcut.

**Promote (an action)**:
To copy a doc-scoped action into its group's `actions.json`, making it
available to every doc in that group, while the originating doc keeps its
own copy.
_Avoid_: Publish, share.

### Agents and watching

**Agent**:
A Claude Code session participating in a doc's conversation. Distinct from
the owner.
_Avoid_: Session (acceptable informally, but "agent" is the role-level term
used in listener/listening language), bot, assistant.

**Listener**:
An entry in a doc's (or group's) `listeners.json` recording that a given
agent is currently watching it. Registration is add-only by the agent
(`POST /api/listen`) and clear-only by the browser/owner
(`POST /api/listeners/clear`) — an agent can volunteer itself but never
remove itself or another agent from the list.
_Avoid_: Watcher, subscriber.

**Watching**:
The ongoing act of an agent reacting to new comments on a doc (or every doc
in a group), implemented as a listener entry plus a live `tail -F` on that
doc's `comments.jsonl` (or a group's `events.jsonl`).
_Avoid_: Subscribing, following.

**Owner**:
The single human user of the hub, as distinct from any agent. The hub is a
single-owner tool: no login, no access control, no concept of multiple
distinct human identities.
_Avoid_: User (used generically elsewhere, but "owner" is the term for the
one human role in this system), client.

### Grouping and lifecycle

**Group**:
A free-form label a doc is optionally created with (`state.json`'s `group`
field), paired with its own lightweight `_groups/<group>/events.jsonl`
structural stream (`new_doc`, `archived`). A doc belongs to at most one
group. Grouping is not a query mechanism over doc content.
_Avoid_: Category, project, collection.

**Archive / Archiving**:
Marking a doc inactive by creating a `.archived` marker file next to its
`state.json`, which removes it from the default `GET /api/docs` listing
without touching any of its content or history. Fully reversible by removing
the marker.
_Avoid_: Delete, close, trash.

**Version**:
The single, whole-document integer counter in `state.json`, bumped by the
server on every write (twice per comment reaction, per the two-write
protocol; once per **Rewrite section**). There is no per-section version.
_Avoid_: Revision, timestamp.

**Rewrite section**:
The agent replaces the `html` of an existing section/item through
`PUT /api/section/html`; the server snapshots the old html into **History**.
This is what SKILL.md calls "edit directly". Never applies to the shared
note section.
_Avoid_: Patch, overwrite.

**Decisions section**:
The section titled "Decisions" that the agent keeps current: one list item
per decision taken, with its reason and the section it came from.

**Open questions section**:
The section titled "Open questions" that the agent keeps current: one list
item per unresolved question; answered items are removed and the answer
moves to the **Decisions section**.

**History**:
The `{html, ts, author?}` snapshots of a section/item's content, appended by the
server right before a **Rewrite section** overwrites it (only when the old
html is non-empty and differs from the new one). `author` is the `agent_id`
that wrote that html (not the one that replaced it); absent when unknown. Shown as "Previous versions"; when the kept count reaches `history.max_entries` the view notes that older versions may have been removed. Not a full versioning/undo
system.
_Avoid_: Undo log, versioning (the project explicitly has no built-in
versioning beyond this).

**Version**:
One state of a section's content: a **History** entry (number = its index + 1)
or the current html (the last version). The number is a display number, not the doc `version` in `state.json`, and it can shift after retention trims old entries. Two versions can be compared in a
**Version diff**.
_Avoid_: Revision, snapshot (for the UI; "snapshot" names the stored entry).

**Version diff**:
A word-level comparison of two versions, computed in the browser: removed
words struck through, added words underlined.
_Avoid_: Changeset, patch.

**Thread bar**:
The slim header (at most 56 px) stuck to the top of a thread page. It shows
the thread title, a purpose line (first non-heading line of the shared note,
which agents write as one plain sentence by convention; hidden when the note
is empty), and a breadcrumb "title > current section".
Below the `xl` breakpoint it also holds a jump list of the sections.
_Avoid_: Toolbar, sticky header.

**Current section**:
The section the scroll position is in, found by the scroll-spy. The thread
bar names it and the table of contents highlights it.
_Avoid_: Active section, selected section.

**Agent instructions**:
Rules the **Owner** writes for the agent in the thread page, stored per **Doc** as a list of variants (name, text, hooks, active flag). Exactly one variant is active. The agent reads the active variant through `GET /api/agent-instructions` at start and after each `agent_instructions_changed` **Control line**. They add to `SKILL.md`; they are not part of the shared note. The owner compares two variants as a **Version diff** (ADR 0056).
_Avoid_: System prompt, shared note (a different thing).

**Hook**:
One of three moments (`before_reply`, `on_comment`, `on_stop`) at which the agent applies extra text from the active variant of the **Agent instructions**. The hub stores and delivers the hook text; it runs nothing (ADR 0056).
_Avoid_: Callback, trigger.

**Pinned note**:
A sticky bar at the top of the thread page that shows the shared note in one
line, expands to full text on one click, and carries a "Proposal pending"
mark while the agent has a pending proposal. Display only: it does not change
how the shared note is saved (ADR 0036, ADR 0041).
_Avoid_: Sticky note, banner.

**Thread search**:
A search box on the thread page and `GET /api/history?q=`: finds a word in
current sections, history entries, comments and replies, and opens the match.
_Avoid_: Find, filter.

**Sanitizer**:
The allow-list filter (`sanitizeHtml()`, DOMPurify) that every rendered
comment, reply, note and old **Version** passes through before it reaches the
page. Removes `<script>`, inline handlers and `javascript:` URLs.
_Avoid_: Escaper (escaping turns markup into text; the sanitizer keeps safe markup).

### Infrastructure vocabulary (still project-specific usage)

**Path prefix**:
The path under which a reverse proxy serves the hub, for example `/coop`. The
pages derive it from `location.pathname` (`PATH_PREFIX`); the hub reads it from
the `X-Forwarded-Prefix` header to build the URLs in the onboarding command and
`GET /api/agents.md`, and ignores a value that is not a plain path.
_Avoid_: Base path, mount point, root path.

**Hub**:
The single shared server process (and its landing page) that serves every
doc as a subfolder of one `DATA_DIR`, on one port.
_Avoid_: Server (acceptable for the process itself; "hub" is the
product-level name for the whole thing, including the landing page).

**View**:
A whole-page layout the hub's landing page (`index.html`) or a given doc
(`doc.html`) renders, as opposed to a section's "Tab" (a mutually-exclusive
pane within one section). "One" is the call sign for the current landing
page view ([0045](../adr/0045-one-split-pane-view-replaces-index-html.md)):
a collapsible thread list on the left, paired with a right pane that loads
the selected thread's `doc.html` in an iframe and keeps its slug in the
`?doc=` query parameter. The grouped thread list is simply how "one" renders
the list — there is no separate flat/ungrouped view or toggle between them.
_Avoid_: Mode, screen (for the whole-page layout); Group view (there is no
longer a dedicated grouped-vs-flat toggle to name).

**Poll / Poll cycle**:
The browser's periodic `GET /api/state?doc=<slug>` (and `/api/actions`)
request, issued every `ui.poll_ms` (2.5s), which is how the page picks up
agent-made changes without a push mechanism.
_Avoid_: Refresh, sync.
