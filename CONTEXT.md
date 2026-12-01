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

**Subthread** _(removed in rework — see `agents/prd.md` §4.2.1)_:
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

**Optimistic (pending) echo**:
The browser's own immediate rendering of a just-submitted comment or tag
edit, before the server confirms it, shown with an amber "wysłano, czeka na
odczytanie" (comment/reply) or "zapisywanie…" (tag edit) treatment. Cleared
once the real entry with the matching client-supplied id appears in
`state.json`.
_Avoid_: Local echo, optimistic update (generic terms — use this project's
specific name when discussing this mechanism).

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
agent on every write (twice per comment reaction, per the two-write
protocol). There is no per-section version.
_Avoid_: Revision, timestamp.

**History**:
The `{html, ts}` snapshot of a section/item's content taken right before it
is overwritten, used informally to support undo-by-conversation. Not a full
versioning/undo system.
_Avoid_: Undo log, versioning (the project explicitly has no built-in
versioning beyond this).

### Infrastructure vocabulary (still project-specific usage)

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
request, issued every `POLL_MS` (2.5s), which is how the page picks up
agent-made changes without a push mechanism.
_Avoid_: Refresh, sync.
