# Feature review 1: resolve-section-action (commit f460cbb)

Verdict: APPROVED

Reviewer ran everything independently (throwaway hub on port 18977, stopped by PID; hubs 8161/8123 and pi bridge not touched).

## Acceptance criteria
- [x] Resolve/Unresolve per top-level section, owner only: UI test + code (`resolveControlHtml`).
- [x] State in `state.json`: `resolved` + `resolved_ts`; visible in `GET /api/state` (curl: alpha `resolved:true`, ts set; others null).
- [x] `PUT /api/section/resolved`, ids per ADR 0010. Curl results:
  - general / artifacts / notatka-wspolna -> 400
  - missing section_id, missing resolved -> 400
  - unknown doc -> 404; unknown section -> 404; nested item id -> 404 (tabs share the nested-id path)
  - body with agent_id -> 403
  - valid -> 200
- [x] Hide outdated collapses exactly Resolved sections (UI test pass; finished status alone hides nothing). `grep OUTDATED` over _template, src, agents, CONTEXT.md: none. "Outdated section" appears only as an _Avoid_ note in CONTEXT.md:110.
- [x] General/Artifacts/shared note: no button (UI test), 400 on API.
- [x] Docs use "Resolved section" (CONTEXT.md, prd 4.2.11, ui-inventory, coop-api).
- [x] Agent reply with text reopens: curl on top-level section and on nested item reply -> `resolved:false`, `resolved_ts` updated. Status-only reply (implementation_status=finished) left `resolved:true`. Reply in general did not touch another section.
- [x] General/Artifacts reply: 200, no Resolved state (cannot reopen). Updated dot covered by existing UI test.
- [x] Touch targets: CSS `.resolve-toggle` min 24 px, 44 px at max-width 768; UI test passes (375 and desktop).

## Test runs
- `.venv/bin/python -m pytest -q -p no:tach`: 339 passed, 1 skipped.
- UI `test_0053_resolve_section_action.py`: 7 passed.
- UI `test_collapse_controls_and_persisted_state.py`: 33 passed.

## Revert check (temp copy)
- Old src + template, new tests: backend collection error (AttributeError, missing symbols); UI 6 failed, 1 passed (the "no button on General/Artifacts" style test passes on old code, as expected).
- Only the reopen line removed: 2 backend tests fail (`test_agent_reply_in_resolved_section_reopens_it`, `..._nested_item_reopens_the_top_level_section`).
Tests are real guards.

## Observations (non-blocking)
1. Reserved-id check runs before doc lookup: `general` on an unknown doc returns 400, not 404. Harmless.
2. Reopen is triggered by any text reply to the target, including one without agent_id (owner via the same endpoint). Matches ADR wording "reply"; agent-vs-owner distinction is the known limitation (follow-up task harden-owner-only-endpoints). The 403 check relies on agent_id in the body; an agent that omits it is not refused (documented, ADR 0008 no auth).
3. Working tree has untracked review-code-1.md, review-ui-1.md, ui1-* screenshots from other reviewers; not part of this commit.

No required changes.
