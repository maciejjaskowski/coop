# 0057. Owner-only endpoints check one owner-request marker

Status: Proposed

Builds on [0008](0008-no-auth-localhost-only.md), [0056](0056-agent-control-from-the-ui.md), [0039](0039-tasks-via-api-endpoints.md) and [0053](0053-resolve-section-action.md). Context: **Owner**, **Resolved section** in CONTEXT.md. Task: `harden-owner-only-endpoints`.

## Context

Four endpoints are meant for the **Owner** only: `PUT /api/section/resolved` ([0053](0053-resolve-section-action.md)), `POST /api/tasks/{id}/complete`, `POST /api/awaiting/clear` and `POST /api/hand-over` ([0056](0056-agent-control-from-the-ui.md); the browser asks for the hand-over). `POST /api/hand-over/answer` is not owner-only: the listening agent calls it, so it must not need the marker. The only guard today is a refusal of a body that carries `agent_id` (403, Resolve only). An agent that leaves out `agent_id` passes. The hub has no auth ([0008](0008-no-auth-localhost-only.md)), and any local process can call any endpoint. So the guard stops an agent that follows `SKILL.md` and makes a mistake. It does not stop an agent that wants to cheat. This ADR chooses how far to go. The choice needs a human, because every option changes what "owner-only" promises.

## Options considered

### A. Keep the `agent_id` check, add it to the two other endpoints

- For: no new concept; a small change.
- Against: the weakness stays. An agent that omits `agent_id` still resolves a section, completes a task and clears an awaiting flag. The rule "refused if `agent_id`" cannot be tested as a guarantee.

### B. A marker header that the browser sends and `SKILL.md` never mentions (recommended)

- One shared check, used by all four endpoints (and by later owner-only endpoints). A request without the marker gets 403.
- The header name and value come from `config.yaml` (a new `owner_marker` section: `header`, `value`). The page reads them from the hub, so there is no copy in code.
- For: stops the real failure (an agent that follows `SKILL.md` and omits `agent_id`); needs no login; one place to change; easy to test per endpoint.
- Against: still not authentication. An agent that reads `config.yaml` or the page source can copy the marker. The guarantee is "an agent never does this by accident", not "an agent cannot do this". The value is in `config.yaml`, so it must stay out of any document an agent reads (`SKILL.md`, API docs).

### C. A per-session secret token

- The hub makes a random token at start and gives it only to the browser page (for example in a cookie or in the served HTML). Owner endpoints require it.
- For: an agent that only has `curl` and `SKILL.md` has no way to learn the token without reading the browser page; stronger than B.
- Against: an agent on the same machine can still call `GET /` and read the token, so it is hard to call this real security without more work. It adds state (token lifetime, restart, several tabs, path prefix) and breaks scripts and tests that call the endpoints. It is close to the auth that 0008 declines to build.

### D. Real authentication (login or OS-level identity)

- For: the only option that makes "owner-only" true.
- Against: it reverses [0008](0008-no-auth-localhost-only.md), costs the most, and the hub is a single-user local tool. Out of scope for this task.

## Decision (proposed)

Choose option B.

- One function checks the owner request. Resolve, task complete, awaiting clear and `POST /api/hand-over` call it. `POST /api/hand-over/answer` does not call it (the agent answers there). A request without the marker gets 403 with the same error shape for all four.
- The marker is a request header. Its name and value are set in `config.yaml`, section `owner_marker` (pydantic model in `storage.py`; env `INTERACTIVE_DOCS_OWNER_MARKER_<KEY>` overrides, as for other sections). The browser gets them from the hub and sends them on every owner call.
- The `agent_id` refusal of 0053 stays as a second check, so an agent that sends `agent_id` is refused even if it has the marker.
- `SKILL.md` and `agents/coop-api.md` say that these endpoints are owner-only, but they do not print the marker value.
- 0053 is not changed in what it decides; the line about "a marker, not authentication" there gets a link to this ADR once this ADR is accepted.

## Consequences

- One test per owner-only endpoint shows that a request without the marker is refused. A new owner-only endpoint must use the same check; the code review checklist gets one line for it.
- Scripts and tests that call these endpoints must send the marker.
- The guarantee stays weak and the docs must say so: the hub is still open to any local process ([0008](0008-no-auth-localhost-only.md)).
- A marker value that leaks into an agent prompt makes the check useless. Rotation is a change in `config.yaml` and a page reload.

## Open questions for the owner

1. Accept option B, or choose A (cheapest), C (token) or D (real auth)? This sets what "owner-only" promises.
2. Is it acceptable that the marker value sits in plain `config.yaml` and is served to the page, so a curious agent can find it? Or must it be random per hub start (option C)?
3. Which other endpoints count as owner-only now (for example shared-note edits, archive, delete)? Only the four, or an audit of all `PUT`/`POST` routes first?
4. Should a refused request be logged or shown to the owner (for example as an event on the doc), so an agent that tries is noticed?
