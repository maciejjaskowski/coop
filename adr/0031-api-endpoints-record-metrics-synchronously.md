# 0031. Agent-reply API endpoints record their own metrics synchronously, not via transcript scan

Status: Partially superseded by [0032](0032-token-usage-source-abstraction.md) —
token-counts-for-API-replies only; the synchronous latency recording and the
explicit omission of `compressed_since_last` carry forward unchanged.

Implementation status: Implemented.

## Context

[0027](0027-polling-metrics-collector-no-hub-hook.md)'s collector identifies
a reply by finding a `Write`/`Edit`/`MultiEdit` tool-call request entry,
targeting a doc's `state.json`, inside the reacting agent's own session
transcript. [0028](0028-agent-reply-via-api-endpoint.md) and
[0030](0030-agent-initiated-section-item-creation.md) later moved an agent's
own reply/section/item writes behind `POST /api/reply`, `/api/section`, and
`/api/item`: the state.json write now happens inside this hub's own
server process, in response to an HTTP call, not as a file-edit tool call
the reacting agent itself makes. An agent that only ever reacts through
these endpoints therefore produces no `Write`/`Edit`/`MultiEdit` entry in
its own transcript at all — [0027](0027-polling-metrics-collector-no-hub-hook.md)'s
detection mechanism cannot see it, not as a transient gap but permanently,
for as long as that agent keeps using these endpoints. This was found by
directly inspecting a reacting agent's own transcript against a doc whose
`state.json` had advanced 27 versions with no metrics ever recorded for it:
the last tool-call-based write visible in that transcript predated most of
that advancement by hours, with every later version bump attributable to
either a delegated sub-agent or a `POST /api/reply` call, neither of which
[0027](0027-polling-metrics-collector-no-hub-hook.md) can observe.

[0027](0027-polling-metrics-collector-no-hub-hook.md) itself considered and
rejected putting collection logic inside the hub's own server process,
reasoning that the server "holds no durable state of its own in memory, and
giving it a second job beyond serving requests statelessly would be a
change to that design, not an extension of it." That reasoning held when
every write still came from an agent editing `state.json` directly and the
only question was how to detect it after the fact. It does not hold for a
write the server performs itself: recording that its own just-completed
write happened is not new durable state or a new responsibility, it is the
same request emitting one more fact about itself before returning — no
different in kind from the request already bumping `version` and appending
to `replies`.

## Decision

`POST /api/reply`, `POST /api/section`, and `POST /api/item` each append
one metrics line to `~/interactive-docs-data/_agents/<agent_id>/metrics.jsonl`
synchronously, immediately after their own `state.json` write succeeds —
using the same file and shape
[0027](0027-polling-metrics-collector-no-hub-hook.md) already established,
with `"source": "api"` added to distinguish provenance.

**Identity.** `agent_id` is now an optional field on each of these three
request bodies, the same convention [0011](0011-listener-registration-asymmetry.md)'s
`POST /api/listen` already uses. A call that omits it (or supplies one that
fails the same safe-identifier check [0027](0027-polling-metrics-collector-no-hub-hook.md)'s
collector already applies) simply records no metric — an accepted gap, not
a guess, same as any other undetectable write.

**Latency.** There is no "first write" vs. "last write" distinction here:
the synchronous write being recorded is both, so `ack_latency_ms` and
`final_latency_ms` are the same value — the time from the doc's latest
comment timestamp (the same best-effort anchor
[0027](0027-polling-metrics-collector-no-hub-hook.md) uses) to the moment
this call's write completed.

**Token counts and compression detection are not recorded by this path.**
The server has no visibility into the calling agent's own token usage or
session state — only a reacting agent's own transcript has that, which is
exactly what [0027](0027-polling-metrics-collector-no-hub-hook.md)'s
collector still reads for a direct-edit write. A metrics line recorded by
this decision simply omits `tokens` and `compressed_since_last`.

**[0027](0027-polling-metrics-collector-no-hub-hook.md) is only partially
superseded.** Its polling collector, cursor file, and
`Write`/`Edit`/`MultiEdit` transcript scan are unchanged and remain the only
mechanism for a write an agent makes by editing `state.json` directly
itself (still possible, still valid, still undetectable any other way).
This decision only replaces that mechanism for writes made through the
three endpoints named above.

## Consequences

- A reply made through `POST /api/reply`/`/api/section`/`/api/item` now has
  its metrics recorded the instant the call completes, with no dependency
  on cron cadence, transcript retention, or the sub-agent/parent-session
  identity collision [0027](0027-polling-metrics-collector-no-hub-hook.md)
  documents — all of which still apply to a direct `state.json` edit.
- A doc whose every reply goes through these endpoints will never have its
  [0027](0027-polling-metrics-collector-no-hub-hook.md) collector cursor
  advance past that doc's latest comment: the transcript scan still finds
  no matching write and still (correctly, per its own "polling lag, not a
  permanent gap" logic) holds the cursor back forever, re-scanning that doc
  every run for no benefit. This is the same accepted cost
  [0027](0027-polling-metrics-collector-no-hub-hook.md) already names for a
  write it can't detect at all (e.g. one made via `Bash`); it just now
  applies far more broadly than when that ADR was written, since the API
  endpoints are the normal way of replying today. Not fixed by this
  decision — the two mechanisms write independent records, not a shared
  cursor.
- Metrics recorded through this path never have `tokens` or
  `compressed_since_last` populated — any report or widget reading
  `GET /api/metrics` must treat those fields as optional per-line, not just
  per-doc, which they already were.
- Omitting `agent_id` from one of these calls is a silent gap: the reply
  still succeeds, only its metric is missing, with nothing surfaced to the
  caller.
