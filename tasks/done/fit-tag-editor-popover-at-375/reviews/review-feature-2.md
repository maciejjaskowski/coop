# Feature review, round 2: fit-tag-editor-popover-at-375

Commit: c4f8ccd. Verdict: **APPROVED**

## Acceptance criteria
1. At 375 px the open tag editor is inside the viewport: MET (tests pass, 0 and 3 tags).
2. Layouts at 768 and above do not change: MET. New classes are `max-md:` only. Tests at 768 and 1440 check width 224 and left edge.

## Checks run
- UI file alone: 7 passed.
- Mutation on a `git archive` copy (all `max-md:min-h-[var(--touch-target-phone)]` removed): 3 failed (input, Save, Cancel), 4 passed. So the new touch-target tests catch the change.
- Backend suite: 359 passed, 1 skipped (sandbox off; with sandbox on, 7 socket tests fail with PermissionError, not a code problem).
- Esc is not in the task criteria (checked the task file). Accepted. The task lists it as a follow-up.

## Findings
1. (info) `upgrade` is now at template v77 (HEAD e8647e2). This branch is v76 on base ad561c1 (v75). Merge will conflict on the version line and changelog. The orchestrator must renumber to v78 at merge.
2. (info) Untracked `src/interactive_docs.egg-info/` is still in the worktree; not committed.
