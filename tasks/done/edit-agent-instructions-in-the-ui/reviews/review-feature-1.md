# Feature review 1: edit-agent-instructions-in-the-ui

Commit 137bbb5. Verdict: **APPROVED** (one should item on the bridge, others small).

## Evidence run
- Backend `-p no:tach --ignore=tests/ui`: 455 passed, 7 failed. All 7 are `tests/test_token_usage.py`, `PermissionError` on socket bind (review sandbox, unrelated to this task).
- `scripts`: 115 passed. `scripts/bridges`: 95 passed.
- UI `tests/ui/test_0056_agent_instructions_editor.py`: 20 passed.
- Mutation checks on `git archive` copies: (1) drop the one-active check -> 2 tests fail; (2) always append the control line -> 1 fails; (3) bridge always sends the block -> 2 fail. The tests guard the main rules.

## ADR 0056 answers
- Q1 per **Doc** for now: met. Store is `<doc>/agent_instructions.json`, no group store, no cross-doc library. Task AC line 1 ("per-Group: see ADR") is answered by Q1.
- Q2 any hooks: met as stored and delivered text (`before_reply`, `on_comment`, `on_stop`) in UI, API, SKILL.md and the bridge block. The hub runs no hook; the agent applies it. This matches "in-app configuration". An on/off flag is not needed now (Nit 2).
- Q4 "A, check B if willing": A (Version diff only) is done with `sharedNoteDiffHtml` over text plus hooks. The ADR text says B is a future extension, so B not built is correct.
- Q3 (hand-over) belongs to the third task. Not in scope.

## Acceptance criteria
1. Per-doc editor: met (`#agent-instructions` panel).
2. Save variant (name, text, active) and compare two as diff: met (UI test covers it).
3. Exactly one active; agent reads at start and after change: met. Server normalises on read; PUT returns 400 otherwise. SKILL.md step 5 note covers Claude Code agents.
4. Control line appended once per change: met; the same list writes no line. The line is skipped by `read_unlanded` (has `type`) and by the bridge (`_handle_line` has no text), so it does not look like a comment.
5. pi-rpc bridge gets the text the same way: met, with a defect (Should 1).
6. Hooks decided before work: met by owner Q2.

Test plan items all present: store, one active, invalid dropped, control line once, `GET /api/instructions` unchanged, Playwright flow, no LLM call.

## Comparison with earlier tasks
Same shape as notes (ADR 0034) and the shared-note control line (ADR 0036/0041): own module and route, tach entry, catalog keys in en and pl, ui-inventory entry, touch-target and focus tests at 375/768/1440, screenshots. The template version comment follows the v100 style. Consistent.

## Implementer open points
- PUT not owner-only (ADR 0057 is Proposed): **acceptable for this round**. 0057 is not accepted, so using its marker would invent behaviour. Required: a follow-up task to apply the marker to `PUT /api/agent-instructions` when 0057 is accepted, and wording in coop-api.md that says the browser-only rule is not yet enforced (Should 2).
- Bridge block before comment text breaks slash commands: **real defect**, Should 1.

## Must
None.

## Should
1. Bridge: a comment that starts with `/` (pi slash command such as `/clear`) must reach pi verbatim. In `_handle_line`, when `text` starts with `/`, send it unchanged and do not update `instructions_sent`, so the block goes with the next normal comment. Add a `test_0056_` bridge test (changed instructions then `/clear` is verbatim; the next comment carries the block). Also set `instructions_sent` only after `send` returns, so a non-crash failure does not mark the block as delivered.
2. Create a todo task "apply owner-request marker to PUT /api/agent-instructions", blocked on ADR 0057. Change the coop-api.md sentence "Browser-only" to say it is not enforced until then.
3. Document in coop-api.md the 400 `agent-instructions needs doc` / `bad doc slug` and 404 `unknown doc` answers (only the variant 400s are listed).

## Nit
1. A second-tab edit shows only after the panel is closed and opened. Listed in Limits; fine.
2. If owners later need to switch a hook off without deleting its text, add an on/off flag in a new task.
3. The bridge sends the block lazily with the next comment, not at the change. This fits pi, which acts only on comments. State it in pi_skill_prompt.md. Optional.
