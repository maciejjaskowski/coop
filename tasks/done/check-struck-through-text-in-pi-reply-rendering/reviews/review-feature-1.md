# Feature review 1: check-struck-through-text-in-pi-reply-rendering (commit 197e5a6)

Verdict: APPROVED

1. Diff vs `upgrade`: only the task file move (tasks/todo -> tasks/review) with the new Implementation section. No code, no todo.md, pi-bridge.pid, hub.pid, plan.md, .claude/settings.json or egg-info. PASS.
2. Cause reproduced independently in real Chrome (throwaway in-process hub, free port, temp data dir, at 1440 and 375 px). Replies `a ~~x~~ b` and `a <del>x</del> b` give `<p>a <del>x</del> b</p>` with computed `text-decoration-line: line-through`. `~5 min and ~10 min`, `~$5 to ~$10` and `~/a and ~/b` give no `<del>`. The cause analysis is sound. PASS. Temp script deleted.
3. Criteria: cause reproduced and written down (yes); not a rendering bug, no code change, finding recorded (yes). The test-plan UI test was run as a temporary test and removed, which fits a no-code investigation. PASS.
4. Open follow-up question, checked here (read only, no content copied): ~/interactive-docs-data/decisions/state.json contains comment 4742274d, and neither state.json nor comments.jsonl contains `~~` or `<del`. So the stored reply is not struck through by `~~` or `<del>`. This does NOT confirm the task's stated cause for that comment. The data has only single tildes (path-like), which render as plain text in my repro.

Non-blocking notes:
- The Implementation section says the open question could not be checked. Add this result: the stored reply has no `~~` or `<del>`, so the owner's observed strike-through is unexplained for that comment (maybe a different reply, an older template, or text changed since). Suggest a follow-up: ask the owner for a screenshot or the exact reply, not "agent wrote it on purpose".
- This review did not edit the task file.
