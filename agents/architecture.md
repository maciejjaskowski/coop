# Architecture decisions

Index of technical decisions made building the interactive-doc hub, following
[MADR](https://adr.github.io/madr/). Each links to its own ADR in `adr/`.

1. [Separate `state.json` (agent-owned) from `doc.html` (browser-owned)](../adr/0001-separate-state-json-from-doc-html.md) — Accepted
2. [Browser polls instead of using WebSockets/SSE (per-doc pages every 2.5s, home/archive every 3s)](../adr/0002-poll-interval-instead-of-websockets.md) — Accepted
3. [`version` is a single whole-document counter, not per-section](../adr/0003-whole-doc-version-field.md) — Accepted
4. [Two-write protocol: comment lands fast, reply/edit follows separately](../adr/0004-two-write-comment-reply-protocol.md) — Partially superseded by [0028](../adr/0028-agent-reply-via-api-endpoint.md) (write 2's mechanism for reply text only), by [0029](../adr/0029-comments-catchup-endpoint.md) (how the agent reads, not the two-write shape itself), and by [0035](../adr/0035-comment-landing-via-api-endpoint.md) (write 1's mechanism) — Accepted by human, Implemented
5. [One shared server process on one port serves every doc](../adr/0005-single-shared-server-process.md) — Accepted
6. [`comments.jsonl` is an append-only, one-way (browser→agent) stream](../adr/0006-comments-jsonl-append-only-one-way.md) — Accepted
7. Each doc keeps its own copy of `doc.html`, not a shared runtime template — Accepted, Superseded by [0038](../adr/0038-live-template-serving-with-version-tagging.md) (file removed from `adr/`; original decision: `POST /api/docs` copies `_template/doc.html` into `<slug>/doc.html` at creation time with `{{DOC_TITLE}}`/`{{DOC_SLUG}}` filled in, and that copy is never re-synced with the template again)
8. [No authentication; binds to localhost only](../adr/0008-no-auth-localhost-only.md) — Accepted
9. [No built-in versioning/undo beyond the comment/reply History mechanism](../adr/0009-no-builtin-versioning-undo.md) — Accepted
10. [Stable kebab-case section/item ids are the whole addressing scheme](../adr/0010-section-ids-as-addressing-scheme.md) — Accepted
11. [Listener registration is add-only by the agent, clear-only by the browser/owner](../adr/0011-listener-registration-asymmetry.md) — Accepted
12. [`tail -F` + Monitor for watching comments, not a push mechanism](../adr/0012-tail-f-monitor-for-comment-watching.md) — Accepted
13. [`server.py` is stdlib-only, no framework or third-party dependencies](../adr/0013-stdlib-only-server.md) — Accepted
14. [Plain JSON files as storage, not a database](../adr/0014-json-files-as-storage.md) — Accepted
15. [Groups are a lightweight label + event stream, not a query mechanism](../adr/0015-groups-as-lightweight-event-stream.md) — Accepted
16. [Actions are a three-scope (template/group/doc) merge, server-owned](../adr/0016-actions-three-scope-merge.md) — Accepted
17. [Optimistic client-side echo for comments and tag edits](../adr/0017-optimistic-client-side-echo.md) — Accepted
18. [Read/unread tracking is implicit — viewing a doc marks it read](../adr/0018-read-tracking-via-implicit-mark-on-view.md) — Accepted
19. [Archiving is a marker file, not deletion or a move](../adr/0019-archiving-via-marker-file.md) — Accepted
20. [`server.py` moves to FastAPI](../adr/0020-fastapi-server.md) — Accepted (supersedes [0013](../adr/0013-stdlib-only-server.md))
21. [Pydantic models validate JSON storage against a schema](../adr/0021-pydantic-schema-validation.md) — Accepted (supersedes [0014](../adr/0014-json-files-as-storage.md))
22. [`GET /api/instructions` proxies `SKILL.md` live, rather than copying it in](../adr/0022-agent-bootstrap-via-api-instructions.md) — Accepted
23. [Column layout and drag-and-drop reordering are client-side presentation state, kept out of `state.json`](../adr/0023-column-layout-drag-drop.md) — Accepted
25. [`src/` layout, `server.py` split into focused modules, `tach` enforces module boundaries](../adr/0025-src-layout-module-split-tach.md) — Accepted (not yet implemented)
27. [Observability metrics are collected by a standalone polling script, not a Claude Code hook of any kind](../adr/0027-polling-metrics-collector-no-hub-hook.md) — Accepted by human, Implemented (partially superseded by [0031](../adr/0031-api-endpoints-record-metrics-synchronously.md) for write-time detection of a reply made through the agent-reply API endpoints; partially superseded by [0032](../adr/0032-token-usage-source-abstraction.md) for token-count reading)
28. [The agent's own reply is posted through an API endpoint, not a direct file edit](../adr/0028-agent-reply-via-api-endpoint.md) — Accepted by human, Implemented (supersedes write 2's mechanism of [0004](../adr/0004-two-write-comment-reply-protocol.md); partially superseded by [0029](../adr/0029-comments-catchup-endpoint.md) for the agent-reads side; partially supersedes [0033](../adr/0033-awaiting-user-input-field.md)'s "no dedicated endpoint for setting" claim, for replies made through `POST /api/reply`; partially superseded by [0035](../adr/0035-comment-landing-via-api-endpoint.md) for its claim that comment-landing stays a direct file edit)
29. [A stateless `GET /api/comments` catch-up read closes the `tail -F` restart gap](../adr/0029-comments-catchup-endpoint.md) — Accepted by human, Implemented (supersedes the agent-reads side of [0004](../adr/0004-two-write-comment-reply-protocol.md) and [0028](../adr/0028-agent-reply-via-api-endpoint.md))
30. [Agent-initiated section/item creation endpoints](../adr/0030-agent-initiated-section-item-creation.md) — Accepted by human, Implemented
31. [Agent-reply API endpoints record their own metrics synchronously, not via transcript scan](../adr/0031-api-endpoints-record-metrics-synchronously.md) — Accepted by human, Implemented (partially supersedes [0027](../adr/0027-polling-metrics-collector-no-hub-hook.md) for write-time detection of a reply made through `POST /api/reply`, `/api/section`, or `/api/item`; partially superseded by [0032](../adr/0032-token-usage-source-abstraction.md) for token counts on this path)
32. [Token usage is read through a `TokenUsageSource` abstraction, not hardcoded transcript scanning](../adr/0032-token-usage-source-abstraction.md) — Accepted by human, Being implemented (partially supersedes [0031](../adr/0031-api-endpoints-record-metrics-synchronously.md) for token counts on the API-reply path; also replaces [0027](../adr/0027-polling-metrics-collector-no-hub-hook.md)'s transcript-based token reading with the same shared source)
33. [`awaiting_user_input` is a separate, browser-clearable field from `implementation_status`](../adr/0033-awaiting-user-input-field.md) — Accepted by human, Being implemented (partially superseded by [0028](../adr/0028-agent-reply-via-api-endpoint.md) for the setting side, when set through `POST /api/reply`; direct state.json edit remains for setting either field without posting a reply)
34. [A doc's `notes.json` is structurally invisible to the agent](../adr/0034-notes-json-agent-invisible.md) — Accepted by human, Implemented
35. [Landing a comment into `comments` is posted through an API endpoint, not a direct file edit](../adr/0035-comment-landing-via-api-endpoint.md) — Accepted by human, Implemented (partially supersedes [0028](../adr/0028-agent-reply-via-api-endpoint.md)'s claim that comment-landing stays a direct file edit; narrows write 1 of [0004](../adr/0004-two-write-comment-reply-protocol.md))
36. [A doc's `shared_note` is the structural inverse of `notes.json`: the agent must always read it, but is never notified when it changes](../adr/0036-shared-note-agent-must-read.md) — Accepted by human, Implemented
37. [Image attachments are uploaded via a dedicated endpoint and stored as plain files, referenced by markdown image syntax](../adr/0037-image-attachments-upload-endpoint.md) — Accepted by human, Being implemented
38. [`doc.html` is served live from the shared template, tagged with `template_version` in `comments.jsonl`](../adr/0038-live-template-serving-with-version-tagging.md) — Accepted by human, Implemented (supersedes 7, each doc's own copy of `doc.html`)
39. [A doc's `tasks.json` is written through API endpoints on both sides, not a direct file edit](../adr/0039-tasks-via-api-endpoints.md) — Accepted, Implemented
