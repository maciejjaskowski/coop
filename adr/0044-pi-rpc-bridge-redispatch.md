# 0044. A standalone pi-rpc bridge daemon redispatches comments into a per-doc `pi --mode rpc` process, over the hub's existing HTTP API only

Status: Accepted

## Context

The only way an agent reacts to a doc's comments, per SKILL.md, is its own
loop: `tail -F`/`GET /api/comments` notifications, landed and judged ("edit
directly" vs. "discuss") by a Claude Code session. That judgment step is a
mismatch for [Pi](https://pi.dev/) — a different coding-agent harness with
its own real `--mode rpc` (JSON over stdin/stdout) and `-p`/print modes —
when the intent (from a grill-me session recorded in the `first-blood` doc,
group `pi-dev`) is for a comment on a `pi-dev` doc to behave exactly like
typing into Pi's own CLI prompt, including stateful built-ins like `/clear`.
Claude Code has no equivalent RPC mode to redispatch into, so this can't be
folded into the existing agent loop — it needs a separate process driving a
separate tool.

Resolved during that grill-me session (Q1-Q9, `first-blood` `general`
section):

- Literal, verbatim redispatch of a comment's text into Pi (not a judged
  edit/discuss decision) — Pi, specifically, not a generic "any CLI tool"
  abstraction, though the interface this decision introduces stays generic
  enough for a future sibling bridge targeting a different tool.
- A separate bridge **process**, not a change to the SKILL.md loop.
- **One persistent `pi --mode rpc` subprocess per doc**, stateful across
  every comment on that doc, not one process per comment — otherwise
  `/clear` and conversational context would mean nothing.
- The bridge talks to the hub **only over its existing HTTP API** — no new
  hub-side route, no filesystem access to the doc data directory.
- The bridge registers its own agent identity, same as any other agent
  calling the listen/reply API.
- On a crashed `pi` process: **flag and pause**, not a silent restart — a
  human (or a comment) must explicitly ask for a restart.
- A manually started script, not a launchd job.

This decision is what those answers resolve into. Whether the bridge is the
*only* reactor on `pi-dev` docs (vs. a parallel Claude Code
`tail -F`/listener also watching them) is a human/process decision — stop
listening via the hub UI — not something this decision's implementation
enforces.

## Decision

### A generic bridge interface, one concrete implementation

A bridge makes commenting on a doc behave like typing into another CLI
tool's own prompt. The interface is deliberately minimal: an instance owns
zero or more independent per-doc sessions, and exposes exactly three
operations — feed a doc's session a piece of text and get its reply back;
discard a doc's session so the next feed starts a fresh one; and report
whether a doc's session is currently paused following a crash. A feed call
raises a dedicated crash signal if the session's underlying process has
died; the interface never restarts a session on its own, by design — only
an explicit discard-and-restart call does.

No plugin registry or config-driven loading exists or is needed: a new
protocol for a different tool is simply a new implementation of the same
three operations, wired in directly wherever a daemon wants to use it. One
concrete implementation exists for Pi.

### The Pi implementation

One persistent subprocess per doc, started lazily on that doc's first feed
call, kept alive (its own stdin/stdout) across every subsequent feed call
for that doc, started with `--no-session` so the bridge-managed turns on
that stdin/stdout pair are not also persisted as a CLI session file.

Pi's own `--mode rpc` wire format is external to this project, owned and
defined by Pi itself. This implementation speaks that protocol, confirmed
against Pi's own published reference for it and against a direct run of
the installed binary, isolated to one piece of the Pi implementation: a
strict one-JSON-object-per-line exchange each direction. A feed call
becomes a request asking Pi to run that text as a prompt, carrying a
per-session incrementing correlation id. The matching reply to that
request reports only whether the prompt was accepted for processing, not
the eventual answer — an outright rejection (for example, no model
configured) is a normal, reportable outcome, not a crash, and its error
text becomes the reply text. Once accepted, unless Pi reports the prompt
was already fully handled without starting any run, the implementation
keeps reading Pi's subsequent stream of activity notifications,
accumulating the incremental reply-text fragments they carry, until Pi
signals that it has no further automatic work queued for that run — a
distinct, later signal from the one marking just that one run's own end,
since retries, compaction, or follow-up work can still continue past that
point. Only the no-further-work signal means the accumulated text is the
complete reply.

A feed call also carries which doc and which section the comment belongs
to, since Pi has no other way of knowing: Pi's own request format for
running a piece of text as a prompt has exactly one field for that text and
no sibling field the model side of Pi's RPC mode actually reads, so both
identifiers travel as plain text prefixes inside that one field instead, on
every feed call: a `<doc>` tag with the doc slug, then a `<section_id>` tag,
each on its own line, then the comment text. They are not separate
structured data, because Pi's own protocol has no place for that.

Amendment 2026-12-06: the `<doc>` tag was added to the message format
(before, Pi had no doc slug and searched for it). The same amendment fixes
how reply text is joined. Pi reports each assistant text block as separate
activity notifications (`text_start`, `text_delta`, `text_end`; see Pi's
`docs/json.md`). A text fragment that does not directly follow another text
fragment starts a new block, and `REPLY_BLOCK_SEPARATOR` (a blank line) is
placed between it and the earlier text, unless a newline already sits at
that join. Fragments of one block are joined as they are. The final text of
a block (`text_end.content`) is not used.

Amendment 2026-12-06 (Proposed): the skill prompt tells Pi to post its
answer through `POST /api/reply` itself, and Pi then ends its turn with a
closing sentence such as "I posted a reply". The daemon used to post that
sentence as a second answer, and the thinking text as a third block. The
bridge now watches Pi's `tool_execution_start`/`tool_execution_end`
notifications: a `bash` call whose command mentions `/api/reply` and ends
without `isError` marks the reply `posted_own_reply`. For such a turn the
daemon posts no thinking and no final text; it only marks the comment
`answered`. A turn where Pi did not post itself keeps the behaviour above.

Amendment 2026-12-06 (Proposed): a comment that carries `new_section_title`
or `new_item_title` makes the daemon create that section (or sub-thread)
through `POST /api/section` (or `POST /api/item`) before landing, and the
comment is then landed, fed and answered in the new node. When the hub
refuses the creation (for example a title with no valid slug), the comment
is not lost: the daemon lands it in the `general` section and posts a reply
there, tied to the comment, that names the title and the hub's reason and
says the section was not created. The comment is not fed to Pi. Only that
line is affected; the doc's worker keeps running and handles the next
comment. This follows the "No lost communication" principle.

Amendment 2026-12-06 (Proposed): a `curl` that exits 0 after an HTTP error
(400, 500) would count as posted, and the answer would be lost. The skill
prompt now tells Pi to call `POST /api/reply` with `curl -f` (or `--fail`),
and the bridge counts a reply call as posted only when its command carries
that flag and the call ends without `isError`. A reply call without the flag
is not counted, so the daemon posts the final text itself. The bridge does
not read the HTTP status from the tool output, because Pi's tool result
format is not part of the protocol this bridge relies on.

A dead process — exited, stdout closed before a reply was read, or an
unparseable response — marks that session paused and raises the crash
signal; so does the process failing to start at all, for whatever reason
(a misconfigured command, among others), since that leaves the session no
better off than one that died partway through. Either way, every
subsequent feed call for that doc keeps raising it until the session is
explicitly discarded and restarted, which also terminates the old process
if it's still alive. This failure mode stays distinct from an outright
prompt rejection, which is Pi's own well-formed answer and never pauses
the session.

### The push daemon

The daemon driving this implementation is an HTTP client of the hub like
any other agent: it registers as a listener on every doc in every group it
watches, through the hub's existing listen endpoints, and polls each
watched doc's comment-catch-up endpoint on a plain sleep loop (no push
mechanism exists, same as every other coop reader — ADR 0012). Nothing new
exists on the hub side for any of this.

Group discovery and a doc's own comment polling are two separate loops,
not one: a single discovery loop resolves which groups and docs the daemon
should be watching, while each doc's own catch-up-land-feed-reply cycle
runs independently on that doc's own worker thread, started the first time
discovery sees that doc. This split exists because Pi's own reply time is
unbounded and entirely out of this project's control — an arbitrarily slow
reply on one doc must delay only that one doc, never the discovery loop or
any other doc's own thread. No new queue sits between discovery and a
doc's thread: the hub's own
catch-up cursor (`since_id`, backed by `comments.jsonl`, ADR 0029) is
already a durable, ordered, per-doc queue, so a doc's thread starting
fresh, or recovering from an unknown cursor, simply replays from that same
endpoint discovery itself reads from — one more in-process queue would
just be a second, non-durable copy of the same ordering guarantee. Crash
isolation (described a few paragraphs below) and the never-unwatch-on-a-
passing-condition discipline this section describes both apply at this
same per-doc-thread granularity now, unchanged from how they applied to a
single shared loop's per-doc bookkeeping before: a thread, once started,
keeps running until that doc's own stop-listening line ends it, same as a
doc's own dict entry used to persist until the same line removed it.

Which groups it watches is discovered on its own, not named up front: each
discovery cycle, the daemon resolves the hub's current group listing and
starts watching any group not already watched that currently qualifies.
Whether a group qualifies is a single on/off choice the operator sets for
the whole daemon:

- the default, safer choice watches only a group whose name begins with a
  reserved prefix, so an operator opts specific groups in one at a time by
  naming them to start with that prefix;
- the alternate choice drops that filter entirely and watches every group
  in the hub, with no selection at all — a deliberate, explicit opt-in to
  "bridge everything," not a safe fallback, and the operator's own
  responsibility to use correctly.

A group that stops qualifying later (for example, renamed to drop the
marker) is never un-watched by this discovery — once watched, a group's
docs keep getting the same doc-level treatment below until something
explicitly stops it, mirroring the per-doc "only an explicit stop-listening
signal drops a watch" rule a few paragraphs down. A group that already
qualifies is also never re-registered as a listener on a later poll cycle;
only its current member-doc list is re-resolved each time, the same
repeated-resolution behavior the previous paragraph's discovery layer
itself relies on against the hub's group listing.

Watching a group resolves its current member docs through the hub's
existing doc-listing endpoint (filtered by group) rather than its own
one-time snapshot: a doc joining the group later is picked up by
re-resolving that same listing every poll cycle, not by tailing the
group's own event stream the way SKILL.md's agent loop does — tailing that
stream would mean reading a file under the doc data directory directly,
which this bridge deliberately never does. A stale/unknown catch-up cursor
is recovered by re-polling from scratch, the same "surface, don't silently
drop" discipline SKILL.md documents for its own agent loop, except here
"surface" means "catch up from scratch" rather than alerting a human
mid-conversation.

Per notification line, the daemon:

1. Drops its own watch for a doc on a "stop listening" control line
   addressed to its own agent identity; ignores one addressed to any other
   identity, same as SKILL.md's agent loop.
2. Skips any line carrying no comment text or no target section (e.g. a tag
   request) — this bridge makes no edit/discuss judgment and applies no
   tags/sections itself, only verbatim text redispatch, unlike the
   SKILL.md loop.
3. Otherwise **always** lands the comment first (idempotent, so repeating
   it after a daemon restart is harmless), so it stays visible in the
   doc's own state regardless of what happens next. Then:
   - if that doc's bridge is paused and the comment's text mentions
     "restart" (case-insensitive): treated as an instruction to the
     bridge, not content for Pi — the session is discarded and restarted,
     the pause clears, and a confirmation reply is posted. This is the
     simplest of the restart triggers raised in the grill-me session: no
     new hub state, no out-of-band signal, just an ordinary comment.
   - if that doc's bridge is paused and the text doesn't mention
     "restart": the comment stays landed but is not fed to the session,
     and no further reply is posted — avoids re-posting the crash flag on
     every single comment made while paused.
   - otherwise: fed verbatim to the session. A crash signal pauses that
     doc and posts a reply flagging the crash and inviting a "restart"
     comment; a normal reply posts the session's own response text back,
     verbatim, the same way.

The daemon process itself holds no durable state beyond each doc's own
catch-up cursor (persisted — see "Surviving a daemon restart" below), its
in-memory pause bookkeeping, and each doc's running Pi subprocess —
restarting the daemon loses the latter two, but loses no comment: the
hub's catch-up endpoint replays anything missed (ADR 0029), landing a
second time is a no-op (ADR 0035), and a comment that was landed but not
yet fed/replied before a crash is simply reprocessed as if new on the next
poll. This is an accepted, documented gap matching the hub's existing
single-process, at-least-once delivery model, not a new failure mode this
bridge introduces.

### The catch-up cursor is persisted across a daemon restart (amendment)

Keeping a doc's catch-up cursor (`since_id`) in this process's own memory
only, with no persistence, is not the harmless gap it might look like: a
missing cursor makes catch-up replay a doc's entire comment history from
the start, and landing being idempotent only means a replayed comment
doesn't appear twice in the doc's own state — it says nothing about
everything else this daemon does per comment once it's landed. Feeding the
comment's text to Pi and posting Pi's reply back through the hub are both
unconditional, not guarded by any "have I already replied to this one"
check, so a missing cursor makes the daemon re-*act* on every comment in
the doc's history, not just re-*see* it: re-feed each one to Pi (consuming
a real model call) and re-post a reply for each. A daemon that restarts
repeatedly compounds this with no process-visible error at all — nothing
the daemon checks for is actually wrong by its own, incomplete definition
of "already handled" — so a doc with only a handful of real comments can
end up with a reply history many times longer than that.

Each doc's `since_id` is therefore persisted to a small checkpoint file
local to this bridge's own process (a flat `{doc_slug: since_id}` map, one
file for every watched doc, written after each comment handled) and
reloaded from there whenever that doc starts being watched, rather than a
doc always starting from an empty cursor. This file is not a second copy of
the hub's own comment history or ordering guarantee — `comments.jsonl`
(ADR 0029) remains the sole durable record of what was said — it is
strictly this process's own "how far did I get" bookkeeping, needed because
nothing else tracks that on this process's behalf. A cursor the hub no
longer recognizes (`UnknownSinceId`, e.g. the doc's history was reset
hub-side) falls back to a full catch-up the same way an unrecognized
in-memory cursor always has. Deliberately kept out of the hub's own data
directory: this bridge talks to the hub only over its existing HTTP API
(the constraint this decision opened with), so its own checkpoint lives in
storage this bridge itself owns, not storage the hub owns.

### Deployment

A manually started script, modeled on the hub's own start script: same
single-process, single PID-file, single-log re-run-safety pattern as that
script, logging to the doc data directory — watching many groups is still
one process and one log, not one per group. Takes the marker-filtering
on/off choice described above, plus the bridge's own identity, the Pi
command to run, the hub's own URL, and a poll interval, as configuration
this script's entrypoint resolves from its environment — the one place
this bridge's code reads environment variables directly, per
`agents/dev-practices.md`'s "never read environment variables directly, go
through a config object" rule. Not a launchd job, per the grill-me
session's answer — started and stopped by hand.

## Consequences

- `pi-dev` docs get a reactor that behaves like a real Pi CLI session —
  stateful context, literal `/clear` support — with zero hub-side API
  changes.
- The hub gains no new route, no new storage shape, and no new writer of
  `comments.jsonl`; this bridge is a client of the same API every other
  agent already uses, so every existing ADR about that API (0028, 0029,
  0035, 0006, 0011) applies unchanged.
- A crashed Pi process — whether it dies mid-conversation or never manages
  to start at all — pauses only that one doc's bridge session, not the
  daemon process — other watched docs keep working, and the paused doc
  recovers with a plain comment, no process restart required.
- One doc's own worker thread running an unbounded-length Pi reply never
  delays discovery or any other doc's own catch-up-land-feed-reply cycle —
  this is what makes the daemon able to serve many docs well even when one
  of them is mid-conversation with Pi for a long stretch.
- The discovery loop itself is isolated the same way a doc's own thread is:
  a hub-API failure there (for example, the hub being transiently
  unreachable) costs discovery one skipped poll cycle, not the daemon
  process itself — since every doc's worker thread is daemon-owned by this
  same process, losing the process would otherwise take down every
  currently-working doc along with the one cycle that actually failed.
- If a human doesn't also tell Claude Code's own SKILL.md loop to stop
  listening on a `pi-dev` doc, both it and this bridge would react to the
  same comment — this decision's implementation does not prevent that;
  it's a listener-management decision the owner makes through the hub UI
  (ADR 0011).
- Choosing to drop the marker-filtering requirement is a real footgun, by
  design: the daemon then watches every group in the hub, forever, with no
  selection mechanism at all — any doc in any existing or future group gets
  redispatched into Pi the moment this choice is in effect. This was
  weighed and chosen deliberately over the safer alternative (treating the
  same toggle as "bridge nothing" instead), on the reasoning that an
  operator turning this off has already decided they want everything
  bridged; it's documented here rather than softened so a future operator
  reads the real behavior before flipping it.
- A group's name, as this daemon's discovery check sees it, is whatever
  canonical form the hub settles a requested group name into, not
  necessarily the exact characters an operator typed when naming it. The
  reserved prefix was chosen with this in mind: naming a group so that its
  leading text, once settled into that canonical form, starts with the
  prefix is sufficient to qualify it, so an operator does not need to type
  the canonical form itself — only to pick a name whose beginning settles
  into it.
- The wire protocol is a format this project doesn't own or define,
  isolated to one piece of the Pi implementation — if a later Pi version's
  own `--mode rpc` schema changes, only that one piece needs to change.
- The bridge's own tests fake the Pi subprocess (a small stand-in script,
  not the real binary) and exercise the hub itself only through its
  existing test client against a throwaway data directory — no real Pi
  binary or running hub server is required to verify this decision's
  behavior.
