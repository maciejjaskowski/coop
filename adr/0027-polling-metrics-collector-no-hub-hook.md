# 0027. Observability metrics are collected by a standalone polling script, not a Claude Code hook of any kind

Status: Partially superseded by [0031](0031-api-endpoints-record-metrics-synchronously.md) —
write-time detection only, for a reply made through `POST /api/reply`,
`/api/section`, or `/api/item` specifically — and by
[0032](0032-token-usage-source-abstraction.md) — token-count reading only,
now done through a shared `TokenUsageSource` instead of this script's own
transcript-`usage`-field scan; the polling collector, its cursor, and the
write-detection transcript scan below carry forward unchanged for a write
an agent makes by editing `state.json` directly itself.

Implementation status: Implemented.

## Context

Agent-reported observability metrics (tokens per reply, ack/final response
latency, context compression frequency — see `agents/prd.md` §3.1) are
computed after the fact from a session transcript, not timestamped live by
a dedicated write-watching hook: a write to a doc's `state.json` is
identified by a `Write`/`Edit`/`MultiEdit` tool-call request entry whose
target-path field matches `<DATA_DIR>/<slug>/state.json`, correlated to its
own result entry by their shared call id, with the result entry's own
timestamp taken as the write time.

An earlier design still relied on a `Stop` hook registered against this
hub's own repository as its trigger. Claude Code hooks are configured per
project directory, and the
interactive-doc skill is meant to be usable from any project directory
against the shared hub — most agents reacting to a doc's comments run with
a working directory that is *not* this hub's own repository, so this hub's
hook registration never fires for them at all. Registering the same hook
in every project directory that might ever react to a doc isn't a viable
alternative either: there is no fixed, enumerable set of such directories,
and nothing should require every unrelated project to carry a
hub-specific hook just in case someone uses this skill from it. The owner's
goal is that no agent, from any project directory, needs any hook
registered anywhere for its metrics to be collected.

Putting the collection logic inside the hub's own long-lived server process
instead was considered and rejected: this hub's own process holds no
durable state of its own in memory, and giving it a second job beyond
serving requests statelessly would be a change to that design, not an
extension of it.

**Verified on this machine** (per this project's own
documentation-first/no-guessing discipline, see `adr/CLAUDE.md`), rather
than assumed:

- This machine runs scheduled jobs via a standard Unix cron daemon;
  `crontab -l` already lists several real entries for unrelated recurring
  jobs on this account. There is no working equivalent of a macOS-style
  per-user launch-agent scheduler available on this machine.
- A session transcript can be located purely from its own session id, with
  no cwd needed, by globbing one level of session-storage subdirectories for
  a file named after that session id — every top-level session transcript
  currently on this machine has a session-id-derived filename unique across
  every one of those subdirectories; no two collide.
- That same glob does not distinguish a top-level session's own transcript
  from a *sub-agent* spawned inside another session that happens to report
  the same identity value as its parent session — a sub-agent's own
  activity lives in a separately named file nested under its parent
  session's own subdirectory, not under a top-level filename matching that
  shared identity value. A collector relying purely on the glob would
  silently resolve to the parent session's transcript instead of the
  sub-agent's own in that case. This is a known, documented limitation, not
  something this ADR resolves.

## Decision

**Mechanism.** Metrics collection is a standalone script, independent of
both Claude Code's hook system and the hub's own request-serving process.
It is not invoked by anything inside a Claude Code session; nothing in
`.claude/` triggers it, and nothing a reacting agent does needs to know it
exists.

**Trigger/cadence.** The script runs on a fixed interval via this
machine's cron daemon, rather than in response to any specific event. Each
run reads every doc's `state.json`, compares its `version` field against a
cursor value the script itself persists from its previous run, and only
processes docs whose version has advanced since then. A run that finds no
doc has advanced produces no output.

**Identity/lookup.** For each doc whose version advanced, the script reads
that doc's own `listeners.json` ([0011](0011-listener-registration-asymmetry.md))
for every agent_id currently listed. For each agent_id, it locates that
agent's own session transcript by globbing every session-storage
subdirectory for a file whose name matches that agent_id — not by a
cwd-anchored path, since the collector has no way to know the reacting
agent's working directory. A glob that matches no file (e.g. a transcript
already cleaned up by retention) or that resolves to a sub-agent's parent
rather than its own activity (see the sub-agent limitation verified above)
is a documented gap: the affected agent_id is skipped for that run rather
than guessed at.

**Write-time detection and latency computation.** Within the located
transcript, a write to the doc's `state.json` is identified by a
`Write`/`Edit`/`MultiEdit` tool-call request entry whose own target-path
field matches `<DATA_DIR>/<slug>/state.json`, correlated to its own result
entry by their shared call id. The result entry's own timestamp is the
write time; `ack_latency_ms` (time to the first such write after a comment)
and `final_latency_ms` (time to the last one before the agent's turn ends)
are computed from it.

**Dedup.** The script persists, per doc per agent, the latest comment
timestamp it has already turned into a metrics line. A later run never
re-emits a metrics line for a write already recorded against that cursor,
even though it re-scans the same transcript and the same doc every time it
runs. `metrics.jsonl` stays append-only of genuinely new events, consistent
with this project's existing append-only discipline for `comments.jsonl`
([0006](0006-comments-jsonl-append-only-one-way.md)) and group event
streams ([0015](0015-groups-as-lightweight-event-stream.md)).

**Location and runtime.** The script lives alongside this project's other
standalone operational scripts, outside the `tach`-governed package
boundaries ([0025](0025-src-layout-module-split-tach.md)) — the same
precedent already set by this project's existing ADR-coverage check script.
It is free to import directly from the storage module that boundary
governs, the same way that existing script already imports from the
package it checks. It runs under this repository's own managed Python
environment rather than a bare system interpreter — unlike a Claude Code
hook, a script scheduled by this machine's own cron entry has no
constraint forcing it to assume an arbitrary, unmanaged interpreter.

**Scheduling.** Installing a cron entry for this script is an operational
step for whoever implements this decision, not something this ADR
performs by existing as a document. The entry takes the same shape as this
account's existing scheduled jobs: a fixed-interval schedule invoking the
script via this repository's managed Python interpreter, with stdout and
stderr appended to a log file under this account's existing log directory.

**Obsoleted.** The `Stop` hook and its registration, and every helper that
existed only to serve that hook's own self-identity resolution (resolving
*its own* `agent_id` from its own environment/payload, since this script
never resolves its own identity — it iterates agent_ids read directly out
of each doc's own `listeners.json` instead), are removed, not kept
alongside the new mechanism. The handful of still-generically-useful
helpers (doc-slug-from-path matching, the metrics-file path convention,
appending a JSONL line, loading a JSON file with a fallback default) move
to a module living alongside the new script, rather than inside
`.claude/hooks/` — once this ADR lands, nothing under `.claude/hooks/`
is metrics-related at all.

**Scope, storage, and failure handling.** The collector only ever looks at
writes under `~/interactive-docs-data/`; nothing outside that tree is in
scope. Each agent's metrics are appended as JSONL lines to its own
`~/interactive-docs-data/_agents/<agent_id>/metrics.jsonl`. Token counts
and context-compression detection are both read from the same located
session transcript as the write-time correlation above. A failure
processing any single doc/agent pair (a malformed transcript, a glob that
resolves to nothing, an unreadable `state.json`) appends an error record to
that agent's own metrics stream rather than raising or writing elsewhere,
so one bad doc never stops the rest of a run.

## Consequences

- An agent reacting to a comment from any project directory gets its
  metrics collected the same way as one reacting from this hub's own
  directory — the collector no longer depends on which directory the
  reacting agent happened to be running in.
- No project directory, including this hub's own, needs a hook registered
  for metrics to be collected at all — the entire mechanism moves out of
  Claude Code's hook system.
- A metrics line only appears after the next scheduled run following a
  write, not the instant that write happens — unlike a `Stop` hook, which
  fired at the end of the very turn that made the write. A short delay
  between a write and its corresponding metrics line becomes a normal,
  expected property of this mechanism rather than a bug.
- The collector depends on a transcript still being present on disk by the
  time it next runs; any retention policy that removes a transcript before
  that run would leave that write permanently unrecorded, not merely
  delayed — a cost this ADR accepts in exchange for removing the
  hook-registration dependency.
- The sub-agent/parent-session identity collision documented above means a
  doc listened to by a sub-agent (one whose own reported identity matches
  its parent session's rather than a value unique to itself) can have its
  metrics silently attributed to, or entirely missed in favor of, its
  parent's own transcript — a known limitation, not newly introduced by
  this ADR (the prior mechanisms shared the same identity concept and the
  same exposure to it), but now load-bearing in a way it wasn't when the
  collector ran inside the reacting agent's own turn.
- Cron is now a dependency of this feature working at all; if the cron
  entry is ever removed from this account, or this mechanism is run on a
  machine without a comparable scheduler, metrics collection silently stops
  with no in-session signal to anyone that it has.
