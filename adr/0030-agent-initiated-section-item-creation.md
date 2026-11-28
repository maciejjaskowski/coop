# 0030. Agent-initiated section/item creation endpoints

Status: Accepted

## Context

An agent reacting to a browser-originated `new_section_title`/`new_item_title`
comment already creates a new top-level section or a new nested item by hand:
slugify the title into a kebab-case id, dedupe that id against every id
anywhere in the doc's `state.json` (every top-level section plus every
nested `items`/`tabs`, recursively, not just direct siblings), append the
new `{id, title, html, comments: [], replies: []}` object to the right
array, bump the doc's top-level `version`, write `state.json` back. This
logic is currently described only in `SKILL.md` and performed as a raw file
edit each time, the same shape `POST /api/reply` ([0028](0028-agent-reply-via-api-endpoint.md))
already moved reply-writing off of.

Separately, an agent today has no way to create a section or item on its own
initiative — only in reaction to a browser-originated comment that already
asked for one. There is no reason this should be reactive-only: an agent
deciding mid-conversation that a topic deserves its own section (independent
of any comment prompting it) has no endpoint for that, and would otherwise
have to fall back to the same hand-rolled `state.json` edit.

## Decision

Two new routes, `POST /api/section` and `POST /api/item`, live in
`routes_comments.py` alongside `/api/reply` (same family: an agent-initiated
write into `state.json`, as opposed to `/api/comment`'s append-only
`comments.jsonl` write). Both are callable by the agent at any time, on its
own initiative — not only in reaction to a browser-originated
`new_section_title`/`new_item_title` comment.

**`POST /api/section {doc, title, html?}`** — creates a new **top-level**
section, appended to the doc's `sections` array.

**`POST /api/item {doc, parent_id, title, html?}`** — creates a new item,
appended to the `items` array of the node identified by `parent_id`.
`parent_id` can be any existing section or item id anywhere in the doc, found
via the same recursive walk over `sections`/`items`/`tabs` that
`/api/reply`'s `section_id` lookup already uses. If the parent has no `items`
field yet, it's initialized to `[]` first. 404 `{"error": "unknown
parent_id"}` if `parent_id` isn't found anywhere in the doc.

Shared behavior:

- `html` is optional on both, defaulting to `""` if omitted.
- 400 if `doc`/`title` (and, for `/api/item`, `parent_id`) is missing, or if
  `title` slugifies to an empty string — same style as this module's other
  handlers and as `create_doc`'s own doc-slug check.
- 404 `{"error": "unknown doc"}` if the doc's `state.json` doesn't load —
  same convention as `/api/reply` and [0029](0029-comments-catchup-endpoint.md)'s `/api/comments`.
- The new node's `id` is always server-generated: `title` slugified into
  kebab-case, then deduped against every id anywhere in the doc's
  `state.json` (document-wide, not just siblings) by appending `-2`, `-3`,
  etc. until unique — the same discipline `SKILL.md` already documents by
  hand for a browser-created section/item, now done once, in one shared
  helper, for both endpoints and both creation paths.
- The new node is `{id, title, html, comments: [], replies: []}` —
  `comments`/`replies` always start empty, same as a browser-created
  section/item.
- Under `storage._write_lock`: append the node, bump the doc's `version` by
  1, write `state.json` back. Returns `{"ok": True, "id": "<final-id>"}` —
  same response shape as `/api/reply`.

This is additive: it does not change `/api/reply` ([0028](0028-agent-reply-via-api-endpoint.md))
or `/api/comments` ([0029](0029-comments-catchup-endpoint.md)), and it does
not retire the browser-originated `new_section_title`/`new_item_title`
comment flow (`SKILL.md` step 6) — that flow still lands the triggering
comment into `comments.jsonl` the normal way; reacting to it can now call
these endpoints instead of hand-editing `state.json`, but the comment-based
trigger itself is unchanged.

## Consequences

- An agent creating a section/item — whether reacting to a browser request
  or acting on its own initiative — gets the same validation, locking, and
  version-bump discipline every other agent-initiated `state.json` write
  already has at the API layer, instead of relying on the agent to replicate
  slugify/dedupe/append by hand in a raw file edit.
- Id collisions are resolved identically everywhere a section/item is
  created (these endpoints, and — once `SKILL.md` step 6 is updated to call
  them — the browser-originated flow too), since both paths funnel through
  the same server-side dedupe helper instead of two independently
  hand-maintained copies of the same logic.
- `state.json` can still be corrupted by a direct edit to `html`/`tags`/
  `comments`/nested structure the same way as before — this ADR only closes
  the gap for creating a new section/item, same narrow scope [0028](0028-agent-reply-via-api-endpoint.md)
  took for reply text.
