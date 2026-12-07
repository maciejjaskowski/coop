# 0053. The owner resolves a section with an explicit action

Status: Accepted (accepted by the product owner, 2026-12-06). The two questions that were open at acceptance were answered by the owner on 2026-12-06 (see Consequences).

Context: **Resolved section** and "Hide outdated" in CONTEXT.md. Builds on [0010](0010-section-ids-as-addressing-scheme.md) and [0014](0014-json-files-as-storage.md). Amends nothing that is Accepted.

## Context

"Hide outdated" collapses sections that look finished. The first rule guessed it from `implementation_status` and tags. A guess can hide a section the owner still wants to read, and it cannot know when the owner has finished with a section. The product owner decided on 2026-12-06 that the owner says it, by an explicit action.

## Decision

- A top-level section has a Resolved state, set and cleared only by the owner. It is stored in `state.json` on the section as `resolved` (boolean) and `resolved_ts` (time of the last change).
- `PUT /api/section/resolved {doc, section_id, resolved}` sets or clears it. Ids address sections ([0010](0010-section-ids-as-addressing-scheme.md)). It is an owner endpoint: the browser calls it, and an agent request is refused.
- General, Artifacts and the shared note cannot be Resolved. The endpoint answers 400 for them, and the UI shows no button.
- "Hide outdated" collapses the Resolved sections and no others. It no longer reads `implementation_status` or tags. The term "Outdated section" is replaced by **Resolved section**.
- The state is backward compatible: a section without the fields is not Resolved.
- The 403 check on `agent_id` is a marker, not authentication: the hub has no auth ([0008](0008-no-auth-localhost-only.md)), so an agent that omits `agent_id` is not refused.
- A write goes through the atomic write of [0046](0046-atomic-state-json-writes.md) and raises `state.version`, as other state changes do.

## Consequences

- `state.json` has two more optional fields per section.
- The owner decides what is hidden; no rule can hide a section by mistake.
- Answered by the owner, 2026-12-06 ("answered by the owner"; the owner said "1A, 2A"). The questions had no printed labels, so the mapping below follows the order and the recommendation in the task `resolve-section-action`. The owner can correct it.
  - Question 1 = A: an agent reply in a Resolved section reopens the section. The reply clears Resolved, and the section shows the updated dot. (B, not chosen: the section stays Resolved and only shows the dot.)
  - Question 2 = A: when an agent replies in General or Artifacts, they show the updated dot. They never reopen, because they cannot be Resolved. (B, not chosen: they reopen.)
- The reopen on an agent reply changes `resolved` to false and sets `resolved_ts`, in the same atomic write as the reply ([0046](0046-atomic-state-json-writes.md)).
