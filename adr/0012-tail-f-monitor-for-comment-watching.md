# 0012. `tail -F` + Monitor for watching comments, not a push mechanism

Status: Accepted

## Context

Claude Code needs to find out about new comments without polling
`comments.jsonl` itself on a timer (which would cost a tool call per check)
and without `server.py` pushing to it (which it's not built to do — see
[0002](0002-poll-interval-instead-of-websockets.md), the same reasoning applies
server→agent, not just server→browser).

## Decision

Claude Code watches a doc by running `tail -n 0 -F <slug>/comments.jsonl` as
a long-lived background process, using the Monitor tool specifically (not
plain `run_in_background`) — Monitor treats each stdout line as its own
notification, which is what a live, never-exiting `tail -F` needs; a bare
background task only notifies on process exit. One `tail -F`/Monitor
registration is needed *per thread watched* — 3 threads watched means 3
separate processes, each seeing only that one doc's comments. Groups add a
second kind of tail, `_groups/<group>/events.jsonl`, for structural changes
(new doc, archived), watched the same way.

## Consequences

- No polling cost on Claude Code's side between comments — `tail -F` blocks
  until the OS tells it a line was appended, and `-n 0` means no replay of
  already-seen history on startup.
- Scales linearly in the number of *processes*, not comments: watching 10
  threads means 10 live `tail -F`s running concurrently, which is fine at
  the number of threads one person works across in a session, but is a form
  of per-thread overhead that a pub/sub or single merged event stream would
  avoid.
- A Monitor registration expires after a timeout (max 30 minutes) and must
  be re-armed with the same command to keep watching — an explicit
  operational step `SKILL.md` calls out, not something that "just keeps
  working" indefinitely without attention.
