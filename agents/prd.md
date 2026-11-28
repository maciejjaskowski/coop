# Interactive Doc Hub — Product Requirements Document

## 1. Problem Statement

**Primary problem:** Working with an AI agent through plain text chat is
mentally tiring. Reading long back-and-forth messages, holding context in your
head, and typing out feedback in words takes a lot of effort. There is a need
for alternative, more visual ways to communicate with an agent — ways that let
a person see a proposal, a diagram, or a piece of work, and react to it
directly, instead of describing everything in prose.

**Secondary problem:** When several pieces of work are happening with an agent
at the same time, it becomes overwhelming to keep track of all of them. A
person can lose track of what is being worked on, what has been agreed, and
what is still waiting for a decision. There is a need for a way to watch many
ongoing threads at once without losing control over what is happening
in each one.

## 2. Purpose & Audience

This document exists to keep the owner's intent and the agents' understanding
of the product aligned as the product evolves.It is a shared reference between the owner and the AI agents they work
with.

It also serves as the source material from which more detailed documents can
later be written: technical requirements, a functional specification, and
architecture decision records. Those documents will go into implementation
detail; this one deliberately does not.

## 3. Success Metrics

The product is working if, over time, the following measurably improve:

1. **Agent efficiency** — the average amount of effort an agent spends per
   request while doing the work.
2. **Clarity of communication** — how often the owner has to ask a follow-up
   question, or has to explicitly ask the agent to show something more
   visually.
3. **Stability of decisions** — how often the owner has to ask for something
   to be changed because it was built differently from what was actually
   wanted the first time.
4. **Owner satisfaction** — how often the owner expresses frustration while
   using the product.

### 3.1 Agent observability metrics (proposed)

These are newly discussed, not yet designed: quantitative, agent-reported
metrics to track alongside the qualitative ones above.

1. **Tokens per reply** — how many tokens the agent consumes producing each
   reply.
2. **Ack vs. final response latency** — how fast the agent gives its first
   (ack) response to a comment, versus how fast it gives its actual/final
   response.
3. **Context compression frequency** — how often (every how many messages)
   the agent's context gets compressed.

This is settled in [ADR 0027](../adr/0027-polling-metrics-collector-no-hub-hook.md),
[ADR 0031](../adr/0031-api-endpoints-record-metrics-synchronously.md), and
[ADR 0032](../adr/0032-token-usage-source-abstraction.md): a standalone,
cron-scheduled script appends per-doc JSONL metrics lines to
`~/interactive-docs-data/_agents/<agent_id>/metrics.jsonl`, detecting write
times from each agent's own session transcript when an agent edits
`state.json` directly itself (ADR 0027); `POST /api/reply`, `/api/section`,
and `/api/item` append their own line to the same file synchronously
instead, for a reply made through those endpoints, where no such transcript
write ever exists to find (ADR 0031). Both paths read token counts the same
way, through a swappable `TokenUsageSource` abstraction (ADR 0032) — today
backed by Claude Code's own OpenTelemetry export, queried from a
VictoriaMetrics backend; empty until that backend is actually provisioned
(a separate, machine-wide decision, not yet made). Compression frequency
remains transcript-only and is never available on the API-synchronous path.
Implemented (metrics recording); token usage: being implemented, pending
OTel backend provisioning.

## 4. Functionalities

### 4.1 Hub home page
### 4.1.1 Grouping related docs together

Docs can optionally be organized into named groups — useful when
several threads belong to the same larger effort. 

The home page can switch
into a "group view" that clusters docs by group, with the most
recently active group rising to the top. 

An agent watching a whole group is
notified whenever a new doc is added to that group or an existing
one is archived, so it does not need to be told about each one individually.

### 4.1.2 A home page listing all active threads

The owner lands on a single hub page that lists every ongoing thread. Each thread shows:
* its name
* whether it has unread replies
* how many topics carry each of the tags done / in progress / waiting for a reply (the free-text tag counts)
* a second row counting how many sections/items are at each fixed work status — not started / queued / in progress / finished (the agent-set work-status counts)
* which agents are currently watching it
* a button to archive it. 

The list is sorted so that whatever was touched most recently — by either side — appears at the top. The page keeps itself up to date on its own, without needing a
manual refresh.

From this page the owner can start a brand new thread by giving it a
title (and, optionally, placing it into a group).

### 4.2 Thread page
A thread is the UI for human for the discussion between human and AI.

### 4.2.1 Thread organization
Each thread is organized into sections.
Each section is an independent conversation with AI agent.
Each section can contain multiple subthreads. A subthread can be started
blank, or in response to a specific comment — when started that way, it
carries a visible backlink badge signalling that origin. Otherwise a
subthread behaves like any conversation.

### 4.2.2 Commenting process

The human writes a
comment under the relevant section, and it appears immediately as "wysłano,
czeka na odczytanie" (the optimistic, or pending, echo of the comment). Once the agent picks it up, it confirms it and the "wysłano, czeka na odczytanie" note disappears.

The agent, in turn, reacts to the comment: 
* writes a reply to the comment
* updates the content of a section
* or otherwise rearranges the doc as instructed

Comments and replies appear together in one running conversation per
section, in the order they happened.

The human can add a new section directly from the page itself, by
using a simple "add" control, giving it a title, and letting the agent pick
it up from there. 


### 4.2.3 Rich, visual comments and content

Anything written in a comment, a reply, or a section's own content can use
real formatting: headings, bullet lists, tables, bold text, links, and code
snippets all render properly.

A comment, reply, or section can also contain an actual
diagram or a live, interactive drawing or chart, image, 
anything rendered and running on the page. 

### 4.2.4 Keeping a record of past versions

When a section's content is changed, its previous content is kept as a
collapsed, read-only historical snapshot. The owner can view this previous
content alongside the current version — but this is a historical record
only, not a rollback or undo feature: the system does not automatically
restore or revert a section to an earlier state.


### 4.2.5 Tracking the status of a discussion and of the work itself

Each section (or item) can carry two independent status indicators, shown
as small colored labels:

- Whether the owner and the agent currently **agree** on what to do, are
  still **pushing back** on each other, or have **rejected** the idea
  altogether.
- Whether the actual **work** behind it is not started, queued, in progress,
  or finished.

These two are tracked separately because agreement and completion don't
always move together — something can be agreed on but not yet started, or
finished even while still under discussion.

Where relevant, a section can also show a small block of supporting
information about who is doing the work, what the task is, how it was
verified, and a short report of the outcome.

### 4.2.6 Labeling conversations with tags

The human (or the agent) can attach free-text labels to a top-level topic —
for example "done," "in progress," or "waiting for reply" are suggested as
quick options, but any custom label can be typed in. Unlike the agreement/
status indicators above, tags are meant to be added and changed casually by
either side at any time, the way a sticky note would be. The hub's home page
shows a running count of how many topics carry each of the tags, so
the owner can see the overall state of their work at a glance.

### 4.2.7 Actions

Instead of typing out common responses every time, a section can offer a row
of small actions (quick-reply buttons) with pre-written comments — for
example "looks good," "needs changes," or "done" — that post that comment
with a single click. These actions can be customized: new ones can be added
with their own label and text, existing ones can be edited directly on the
page (with a live preview of how the text will render), and an action
created for one specific doc can be "promoted" so that every doc in the same
group gets access to it too.

### 4.2.8 Unread tracking

Replies the owner hasn't seen yet are marked with a "NEW" badge the first
time the thread is opened after they arrive, and then the badge clears
on its own. The home page shows a
simple unread indicator on any thread that has something new waiting.

### 4.2.9 Starting a new doc with sensible defaults

Creating a new doc only requires a title (and, optionally, a
group). The new doc starts with two ready-made starting points: a
general discussion area to kick off the thread, and a dedicated area
for files, reports, and other artifacts produced while the work happens —
so the owner never starts from a completely blank doc.

### 4.2.10 Archive

A doc that is no longer active can be archived with one click,
which removes it from the main list without deleting anything — all of its
content and history remain intact and can still be viewed. 

Archived
docs live on a separate page, from which they can be restored to
the main list at any time.

### 4.2.11 A page that doesn't fight the owner while they're using it

While the owner is in the middle of typing a comment, filling out an action
edit, or has deliberately expanded or collapsed a section, the page keeps
updating the parts that changed elsewhere without disturbing what the owner
is actively doing. Collapsed/expanded state of each section is also
remembered between visits, so the owner's reading layout doesn't reset every
time they come back.

### 4.2.12 Private notes, kept away from the agent

Within a thread, the owner can keep their own notes — short, titled, written
in the same rich formatting as everything else on the page — purely for
themselves. Any number of notes can be created, edited, and removed, each
addressed and managed independently of the others.

These notes are different from everything else on the page in one important
way: they are for the owner alone. The agent never sees them, never reads
them, and never writes to them — by design, not just by convention. They are
not part of the conversation with the agent and are not meant to influence,
or be influenced by, what the agent does. This makes them a place to jot
down a private thought, a reminder, or a draft — something the owner wants
to keep track of without it becoming part of what the agent is working from.

### 4.2.13 A shared note the agent is required to read

Separate from private notes, a doc can also have a single shared note — one
per doc, not a list. Like a private note, the owner edits it directly in the
browser and the agent is never notified when it changes: there is no
comment, no reply, nothing added to the thread. Unlike a private note, the
agent is required to read this one before responding to anything in the
doc — it functions like a standing instruction scoped to that one document,
the same role a project's own instructions play for the agent in general,
just narrower.

This makes the shared note the right place for a reminder, a constraint, or
context the owner wants kept in front of the agent at all times without
having to repeat it in every comment — "always answer in short sentences,"
or "this doc is about last year's numbers, not this year's" — something
that should shape every response in the doc, not just the one it was
mentioned in.

### 4.2.14 Pasting a screenshot into what you're writing

Anywhere the owner is writing something — a comment, a reply, a section, a
private note — they can paste or drop in a screenshot and have it appear
inline with the text, the same way it would in a chat app. No separate
upload step, no attaching a file alongside the message as a second thing:
the image becomes part of the text itself, shown in place wherever it was
dropped.

This is for pictures only, not general file attachments — a screenshot of an
error, a mockup, a chart someone is reacting to. The agent needs no special
way to look at one: once a comment or note mentions an image, the agent can
simply look at the referenced file the same way it looks at any other file
it is given, without a separate step for "this one happens to be an image."

### 4.3 Agents Perspective

An agent can register itself as watching a doc (or a whole group),
so that it keeps reacting to new comments as they come in. 

### 4.3.1 Watching a doc, and stopping

The owner can see,
on the home page, exactly which agents are currently watching each
doc, and can remove any one of them with a single click — at which
point that agent stops reacting to that thread and leaves a short note saying
it has stopped.


### 4.3.2 Onboarding a new agent

A link on the home page lets a new agent that isn't already familiar with
this way of working read the full set of conventions it needs to follow, so
it can start participating correctly without the owner having to explain the
system by hand each time.



### 4.4 Known, accepted limitations

This is a single-owner tool: it is meant to be used by one person at a time,
with no login or access control, and is not designed for a wider team.

## 5. Key Technical Decisions

### 5.1 Server framework: FastAPI replaces the stdlib-only server

The owner decided that `server.py` will be rewritten on top of FastAPI
(running under Uvicorn) instead of the stdlib-only `http.server` approach it
used before. The existing API surface (endpoint paths, methods, JSON
shapes — see `architecture.md`) stays the same; this is a framework swap
underneath it, not an API redesign. It replaces
[ADR 0013](../adr/0013-stdlib-only-server.md) ("stdlib-only server") with
[ADR 0020](../adr/0020-fastapi-server.md). The process model is unchanged: still
one shared server process on one port, localhost-only, single-user (see
[ADR 0005](../adr/0005-single-shared-server-process.md) and
[ADR 0008](../adr/0008-no-auth-localhost-only.md)).

### 5.2 Storage: schema validation via Pydantic models

The owner also decided that the hub's JSON/JSON-lines storage
(`state.json`, `comments.jsonl`, `listeners.json`, `actions.json`,
`read_state.json`, group `events.jsonl`) will be validated against Pydantic
models instead of staying schema-less. This does **not** change the storage
format — it is still plain JSON/JSON-lines files on disk, inspectable with
ordinary tools, not a database — it changes what validates their content. It
replaces [ADR 0014](../adr/0014-json-files-as-storage.md) ("JSON files as
storage, no schema") with
[ADR 0021](../adr/0021-pydantic-schema-validation.md). The same Pydantic models
back both the FastAPI request/response boundary and the on-disk file shapes.

### 5.3 Status: implemented

Both decisions above are recorded as ADRs 0020 and 0021, and
[ADR 0013](../adr/0013-stdlib-only-server.md) and
[ADR 0014](../adr/0014-json-files-as-storage.md) are marked Superseded (left in
place as historical record, not deleted). **The migration is done**:
`server.py` now runs on FastAPI + Uvicorn, with `requirements.txt` pinning
`fastapi`, `uvicorn`, and `pydantic`. A Pydantic model backs every on-disk
file shape (comments, replies, doc state, listeners, actions, read state,
group events, tag-request/stop-listening control lines), used for both
request/response validation at the API boundary and for reading/writing
these files from disk. Models use `extra="allow"` throughout, so a file
predating a field, or carrying one this server doesn't know about yet,
still round-trips instead of being rejected — ADR 0021's intentional
forward/backward-compatibility tradeoff. One detail not in the original
ADR text, added during implementation: malformed nested entries (e.g. a
comment missing `text`) are dropped individually rather than failing the
whole containing list or doc — a bad leaf node no longer nukes an entire
doc, just that one entry.

## 6. Non-goals

**Open Question:** the owner has not yet defined explicit non-goals for this
product. This should be revisited with the owner before the next revision of
this document, rather than guessed at here.

## 7. Timeline

Not applicable. This product is developed iteratively, driven by ongoing
feedback rather than a fixed deadline or release schedule.
