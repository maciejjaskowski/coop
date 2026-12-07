---
ui_principle: No lost communication
adr: [adr/0044-pi-rpc-bridge-redispatch.md]
findings: []
severity: high
---

# Bridge handles browser-created sections and items

## Problem
Adding a new section from the browser does nothing with the pi bridge. The browser sends a comment with `section_id: "__doc__"` and `new_section_title`. The bridge tried to land it on `__doc__`, got 404 from `POST /api/comment/land`, logged an error and skipped the comment. No section was created and pi never saw the text.

## Evidence
- Live hub 8123, doc `knowledge-1-2`: comment `18c9250d5e204af0b3e3ed868566bb5e`, `new_section_title: "sekcja"`, text "test dodania sekcji". `pi-bridge.log` shows `comment/land 404` for it.
- The apparent "bridge stopped polling this doc" was not a polling bug. See Implementation.

## Acceptance criteria
- [x] A comment with `new_section_title` makes the bridge call `POST /api/section` (with `agent_id`) first; the returned id is the `section_id` for land, pi and every reply.
- [x] A comment with `new_item_title` makes the bridge call `POST /api/item` under `section_id` the same way.
- [x] A failed creation is logged and skipped, and does not stop that doc's worker.
- [x] `pi_skill_prompt.md` and `agents/coop-api.md` describe this.

## Test plan
- `scripts/bridges/test_daemon.py`: new section, new item and failed creation, against the real hub app.

## Implementation
- `scripts/bridges/hub_client.py`: `create_section` and `create_item` return the new id.
- `scripts/bridges/daemon.py`: `_handle_line` resolves the section id (`_resolve_section_id`) before landing. Constants `NEW_SECTION_TITLE_FIELD`, `NEW_ITEM_TITLE_FIELD`. Module docstring updated.
- `scripts/bridges/pi_skill_prompt.md`, `agents/coop-api.md`: describe the behavior.
- Tests: `test_new_section_comment_creates_the_section_then_lands_and_replies_in_it` and `test_new_item_comment_creates_the_item_under_its_parent_then_replies_in_it` fail without the fix; `test_failed_section_creation_does_not_stop_the_docs_worker` guards the error path.
- Root cause of the "stopped polling" report: no defect. Each doc has one worker thread that handles a line end to end. The pi turn for the preceding comment took 79.9 s (`send timing total=79.860s`), and the worker does not poll during that time. Polling resumed at 13:53:21 right after the reply. A comment sent while pi is busy is not landed in the doc until that turn ends; that is the follow-up below, not fixed here.
- Not done: `parent_comment_id` (`spawned_from_comment_id` on a new item) is not set by the bridge; the legacy sub-thread is no longer sent by the browser. A crash between creating the section and landing the comment would create a second section on reprocess (same accepted gap as ADR 0044).

## Review
Round 1: feature reviewer APPROVED, code reviewer APPROVED, UI review N/A (backend only). Reports in `tasks/done/bridge-handle-new-section-comments/reviews/`.
Non-blocking notes:
- A failed section creation leaves the user with no landed comment and no reply. Follow-up: `report-failed-section-creation-in-pi-bridge`.
- ADR 0044 text was not updated to mention section creation (accepted ADR; only the module docstring changed).
- A crash between creating the section and landing the comment makes a second section on reprocess (gap stated in the task file).
