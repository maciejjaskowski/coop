# Code review 1: resolve-section-action (commit f460cbb)

Verdict: CHANGES REQUESTED (3 small items, no blocker).

Checks run: backend suite `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`: 339 passed. UI tests not run (playwright is not installed in this venv). `rg "OUTDATED_|isOutdatedSection|outdatedSectionIds|hasUpdatedDot"` in `_template`, `src`, `tests`: no hit.

## Findings

1. Weak assertion (test quality). `test_agent_reply_in_resolved_section_reopens_it` asserts `section.resolved_ts >= before`. The time has 1 s resolution, so equal passes. Mutation in a temp copy: remove `section.resolved_ts = now_iso()` from `reopen_resolved_section` -> all 18 tests still pass. Fix: store an old `resolved_ts` (or monkeypatch `now_iso`) and assert it changes.
2. Comments in code (rule: no comments). New: `"""ADR 0053."""` in `storage.set_section_resolved`; `"""ADR 0053: an agent reply anywhere ... reopens it."""` in `reopen_resolved_section`; class docstring of `SetSectionResolvedRequest` in models.py. The ADR number is traceable from the commit and test names. Remove them; if the reopen intent needs a name, rename to `reopen_resolved_section_on_agent_reply`. The agent_id remark belongs in coop-api.md only. The v66 changelog block in the template head follows the file's existing convention; accepted.
3. agent_id 403 limitation (honesty). The task file ("Known limitations") and `tasks/todo/harden-owner-only-endpoints.md` state it honestly: an agent that omits `agent_id` is not refused. But `agents/coop-api.md` ("A body that has `agent_id` is an agent call and gets 403") and ADR 0053 ("an agent request is refused") read as a real guarantee. Add one sentence to both: the check is a marker, not authentication; an agent without `agent_id` is not refused (ADR 0008; follow-up `harden-owner-only-endpoints`). Also the ADR index line in `agents/architecture.md` still says "two open questions to settle at implementation time" and lacks "Implemented" (compare 0052); update it.

## Passed

- Magic constants: `GENERAL_SECTION_ID`, `ARTIFACTS_SECTION_ID`, `UNRESOLVABLE_SECTION_IDS` named in `storage.py`; `routes_docs.py` uses them. No env access added; no new tunable value.
- Escaping (ADR 0051): `resolveControlHtml()` puts the id through `escapeHtml` into `data-section-id`; the handler reads `this.dataset`. No id is interpolated into JS.
- Atomic write: `set_section_resolved` mutates and writes under `write_lock` via `write_doc_state` (os.replace, ADR 0046), version +1 (mutation removing the bump is caught). The reopen is in the same lock and write as the reply (test covers version +1). Status-only reply does not reopen (tested).
- Private imports: none (`_walk_targets` used inside `storage.py` only).
- OUTDATED_* removal complete in code. Docs updated: CONTEXT.md, prd.md, ui-inventory.md, coop-api.md match the code (400/404/403, version +1, reopen on text only, nested ids 404). Remaining "outdated" strings: the kept `#hide-outdated` label (documented) and a history note in the template changelog. Template version 66 has an entry. Test file names match ADR number.
- Other mutations in temp copy: reopen sets `resolved=True` -> 2 fail; `resolved_ts` not set in `set_section_resolved` -> 2 fail; reserved check removed -> 3 fail.

## Minor (not blocking)

- `setSectionResolved()` ignores the fetch result; on an error the optimistic state stays until the next poll. Say so in ui-inventory.md.
- `tests/ui/test_0053_resolve_section_action.py` has lines of 147 and 159 characters (JS strings); backend sources have none over 120. The repo sets no line limit.
- The reserved-id check runs before the doc lookup, so an unknown doc with `general` gives 400, not 404. Harmless.
- `isResolvableSection` repeats the server list in JS (same duplication as before; server stays the authority).
