# 0039. A doc's `tasks.json` is written through API endpoints on both sides, not a direct file edit

Status: Accepted

## Context

A Claude Code session working a doc thread often recognizes a concrete unit
of work that needs doing -- something the user should see tracked
independently of the comment/reply thread it was spotted in. The owner
wants a lightweight per-doc task list for this: the agent creates a task and
advances it through a small set of in-progress states, while only the
browser/user may mark one done.

Two established, conflicting precedents exist for how an agent write to a
per-doc file should happen:

- [0014](0014-json-files-as-storage.md)'s original "plain JSON files, agent
  edits them directly" model, still how `state.json` itself is edited by
  Claude Code's own tools.
- [0028](0028-agent-reply-via-api-endpoint.md), [0030](0030-agent-initiated-section-item-creation.md),
  and [0031](0031-api-endpoints-record-metrics-synchronously.md), which moved
  the agent's reply/section/item writes *off* direct file edits and onto
  dedicated API endpoints specifically so the server -- not a transcript
  scan -- is the one source of truth for when an agent-initiated write
  happened, with metrics recorded synchronously at that moment rather than
  inferred after the fact.

These two precedents disagree on exactly the question a new agent-writable
file raises, so the choice needs to be made explicitly rather than
defaulting to whichever one the implementer reaches for first.

[0034](0034-notes-json-agent-invisible.md) and [0036](0036-shared-note-agent-must-read.md)
are a different axis entirely -- they're about which side is ever allowed to
*read* a file, not which side writes through an endpoint vs. a direct edit.
Neither applies here: both the agent and the browser need to read and write
`tasks.json`, just different subsets of its state.

## Decision

A doc's tasks live in `<slug>/tasks.json`, a JSON array of:

```json
{
  "id": "<uuid4 hex>",
  "name": "<task name, max 6 words>",
  "status": "new" | "in-progress" | "review" | "done",
  "source_doc": "<slug>",
  "created_ts": "<ISO8601>",
  "updated_ts": "<ISO8601>"
}
```

A missing file is treated as an empty list, the same convention
`notes.json`/`shared_note` use for a doc that doesn't have one yet -- no file
is created until the first task exists.

Every write, from either side, goes through an API endpoint -- the
0028/0030/0031 precedent, not 0014's direct-edit one:

- `POST /api/tasks {doc, name}` -- agent-initiated creation. `status` is
  always server-set to `"new"`; `id`/`created_ts`/`updated_ts` are always
  server-generated, never caller-supplied, same convention as
  `PostSectionRequest`. `name` is validated server-side against a 6-word
  limit at creation time and rejected with 400 on violation -- never
  silently truncated, since a truncated task name could silently drop the
  part that made it specific.
- `POST /api/tasks/{id}/status {doc, status}` -- agent-initiated transition
  to `"new"`, `"in-progress"`, or `"review"` only. A request naming `"done"`
  is rejected with 400, pointing the caller at the completion endpoint
  instead.
- `POST /api/tasks/{id}/complete {doc}` -- the only route that may ever set
  `status` to `"done"`. Browser-initiated only. On success, besides updating
  `tasks.json`, it appends a `task_done` control line to that doc's
  `comments.jsonl`:

  ```json
  {"type": "task_done", "doc": "<slug>", "task_id": "<id>", "id": "<uuid4 hex>", "ts": "<ISO8601>", "template_version": <int|null>}
  ```

  mirroring exactly how `POST /api/listeners/clear`
  ([0011](0011-listener-registration-asymmetry.md)) appends its
  `stop_listening` control line, including `template_version` tagging
  ([0038](0038-live-template-serving-with-version-tagging.md)). This is how
  an already-running agent session discovers the completion through its
  existing `tail -F` watch on `comments.jsonl`, with no extra polling needed.
- `GET /api/tasks?doc=<slug>` -- a dumb read of the full list, analogous to
  `GET /api/state`, used by the browser's own per-doc widget.

Unlike `/api/reply`/`/api/section`/`/api/item`, these endpoints do not call
`storage._record_api_reply_metric`: that metric measures latency from the
most recent comment to a reply, and task creation/status changes aren't
replies to a comment -- there is no comparable "time since prompt" to record
for them.

## Consequences

- An agent never edits `tasks.json` directly, and never needs file-locking
  discipline of its own for it -- every write, from either side, serializes
  through the same `storage._write_lock` the rest of this package's
  JSON-file writes already use, inside `tasks.py`.
- The "done" transition is enforced in exactly one place
  (`POST /api/tasks/{id}/complete`), not by convention the agent is trusted
  to follow -- the status-setting endpoint's own allowlist makes "agent sets
  done" a 400, not a documentation note.
- A long-running agent session's existing `tail -F`/`GET /api/comments`
  catch-up machinery ([0029](0029-comments-catchup-endpoint.md)) is reused
  as-is for task completion notifications -- no new watch mechanism, no new
  polling loop.
- `tasks.json` joins `notes.json`/`shared_note`/`listeners.json`/
  `actions.json` as another per-doc side-file with its own schema and its
  own narrow set of endpoints, rather than growing `state.json` itself or
  `comments.jsonl`'s own entry shapes.
