# Feature review 1: bridge-handle-new-section-comments

Commit ded68c6. UI review: N/A (backend only).

## Does it solve the bug?
Yes. The browser (`_template/doc.html:4176`) posts `section_id: "__doc__"` with `new_section_title`. The old bridge landed on `__doc__` and got 404. Now `_handle_line` calls `_resolve_section_id` first. It calls `POST /api/section` (or `POST /api/item` under `section_id`) with the bridge `agent_id`. The returned id is then used for land, `working` state, pi send and all replies.

## Checks
- Contract: `agents/coop-api.md` lines 34-35 give `POST /api/section {doc,title,agent_id}` and `POST /api/item {doc,parent_id,title,agent_id}`, both returning `{ok,id}`. `hub_client.create_section` / `create_item` send exactly these fields and read `id`.
- Acceptance criteria in the task file: all four are met (section first, item first, failure logged and skipped, both docs updated).
- Tests: `scripts/bridges` 54 passed. Full suite `.venv/bin/python -m pytest -q -p no:tach`: 321 passed, 1 skipped (sandbox disabled). The 3 new tests use the real hub app and cover section, item and failed creation.
- Live run on a throwaway hub (port 18931, scratch data dir, hub stopped by PID afterwards; hubs 8161/8123 and the live bridge not touched): created a doc, started a daemon (fake bridge) on it, posted a comment with `section_id: "__doc__"` and `new_section_title: "Moja sekcja"`. Result: section `moja-sekcja` created, comment landed in it, reply `reply:new sec text` posted in it, comment `agent_state: answered`. Bridge sent `(doc, text, "moja-sekcja")` to pi. This reproduces the original knowledge-1-2 failure path and shows it fixed.
- The failure path (title `!!!`, no slug) is skipped and the next comment is still handled (test).

## Non-blocking notes
1. When creation fails, the user comment is never landed and gets no reply, so the user sees nothing. It matches the task criterion ("logged and skipped") but conflicts a little with the "No lost communication" principle. Suggest a follow-up task.
2. Crash between create and land makes a duplicate section on reprocess. The task file states this gap.
3. ADR 0044 text was not updated to mention section creation. Only the module docstring was. Optional.

Verdict: APPROVED
