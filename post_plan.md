# Post-plan — deferred review findings

Review subagents sweep each `plan.md` item's diff before its checkbox is
checked. Anything they flag that isn't wrong-enough to block the checkmark,
or is a real improvement but out of scope for this plan, lands here instead
of blocking Phase 1/2 — the owner (not the review subagent) decides what's
"relevant now" vs. "later," per their explicit instruction on the `missing`
thread.

## 1. Commit hygiene: Phase 2 server.py work landed inside a docs-only commit

A review sweep after Phase 1/2 found that commit `9c09d03` ("Fix broken
adr/ relative links and wrong pending-comment quote") silently bundles in
the entire `_work_status_counts()` server.py feature, the
`_template/state.json` deletion, and the `_create_doc` docstring fix —
none mentioned in that commit's message, caused by two teammates' `git add
-A && git commit` racing in the same worktree. Verified functionally
correct (the orchestrator independently diffed and confirmed every piece
landed intact); this is a provenance/traceability issue only, not a bug.

**Decision: defer.** Not worth rewriting history on a throwaway branch
that hasn't merged to master yet. Worth remembering for future multi-agent
phases: have each teammate `git add <specific files>` rather than `-A`, or
serialize commits, to avoid this race.

## 2. Commit hygiene (again): ADR 0024 hook files landed inside the FastAPI migration commit

Same race, third occurrence this project (Phase 2 hit it once; Phase 3 hit
it again): `hook-impl` staged `.claude/hooks/{stop_metrics,write_times,
_metrics_common}.py` and `.claude/settings.json`, then `backend-impl`'s
near-simultaneous `git commit` for the FastAPI/Pydantic migration
(`90470a3`) swept those staged-but-uncommitted files in too, since both
agents share one git index in this worktree. `hook-impl`'s own `commit`
immediately after found nothing left to commit. Verified: all 4 files are
present and correct in `90470a3`'s tree — functionally fine, provenance
issue only, same as item 1.

**Decision: defer**, same reasoning as item 1 — not worth rewriting history
pre-merge. Explicitly telling every teammate going forward: stage and
commit in the same breath (no gap between `git add <files>` and `git
commit` where another agent's commit can sweep your staged files), and
keep using `git add <specific files>`, never `-A`.

## 3. Commit hygiene (third occurrence): test-impl's test file landed in docs-impl's ADR commit

`docs-impl` ran `git add adr/0024-agent-observability-metrics.md && git
commit`; `test-impl`'s concurrently-staged `tests/test_version_bump.py`
got swept into that commit (`f800d1f`, "docs(adr-0024): mark
observability-metrics ADR as implemented"). Content verified correct and
unrelated to the ADR change. Same pattern as items 1-2, third distinct
occurrence in one project — "stage and commit in the same breath" alone
isn't fully preventing this, since two agents can still both be mid-commit
at once.

**Decision: defer** the history itself, same as before. But escalating the
mitigation past "stage and commit quickly," since that's a race-window
shrink, not a fix.

**Correction (test-impl caught this):** `git commit -m "..." -- <paths>`
alone only works for already-tracked files — for a brand-new untracked
file, `commit -- <path>` errors ("pathspec did not match any tracked
files") since commit's pathspec filters tracked-file diffs, it doesn't
stage new files. The part that actually removes the race is having no gap
between staging and committing, not the pathspec-on-commit syntax itself.
Correct form for every teammate going forward: run `git add -- <files> &&
git commit -m "..." -- <files>` as a single shell/tool call (one `Bash`
invocation, `&&`-chained) so there is no separate turn where another
agent's commit can land between the add and the commit.
