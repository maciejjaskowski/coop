# Feature review, round 1: fit-tag-editor-popover-at-375

Commit: c2a27e3. Verdict: **APPROVED**

## Acceptance criteria
1. At 375 px the open tag editor is fully inside the viewport: MET. The form gets `max-md:fixed max-md:left-2 max-md:right-2 max-md:top-auto max-md:w-auto`. The screenshot `tag-editor-375.png` shows the popover with 8 px margins. UI tests (0 tags and 3 tags) pass.
2. Layouts at 768 and above do not change: MET. The new classes are all `max-md:` only, and the base classes (`absolute left-0 top-full w-56`) stay. Tests at 768 and 1440 check width 224 and left edge equal to the `+tag` button. They pass.

## Checks run
- New UI test alone: 4 passed (26 s). It needs the sandbox off, because the hub binds a local port. With the sandbox on, it hung with no output.
- Mutation on a `git archive` copy (all `max-md:` classes removed): 2 failed, 2 passed. The 375 tests fail (right edge 491.34 > 376). The 768 and 1440 tests still pass, as expected.
- Template version: v75 to v76, with a changelog line. The `ui-inventory.md` entry is updated.
- Task file has `## Implementation` and screenshots in the right folder. Task file moved from `todo` to `review`. Same shape as earlier tasks in `tasks/done/`.
- Test is in the style of earlier ADR tests (`test_NNNN_*.py`, `pytest.mark.ui`).

## Findings
1. (info) Untracked `src/interactive_docs.egg-info/` is in the worktree. It is not in `.gitignore`, so a careless `git add -A` could commit it. It is not in commit c2a27e3. The orchestrator should not add it at merge. Consider adding it to `.gitignore` as a follow-up.
2. (info, low) `max-md:top-auto` with `fixed` puts the popover at its static position (under the `+tag` button), not at a fixed screen place. This is fine in the screenshot. If the page scrolls while the popover is open, it will move with the page start position only on open. Not a blocker. The task already lists the covering of content as a known limitation.
3. (info) The Implementation section says the venv has no playwright (`uv run --with playwright`). The reviewer used `/tmp/claude/pw`. No action.

No blocking findings.
