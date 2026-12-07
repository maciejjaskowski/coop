# Feature review 1: mark-0052-thread-switch-amendment-proposed-in-adr-header-and-architecture

Commit ae7fe8c. Verdict: APPROVED. UI review: N/A (docs only).

Commit holds all claimed files (ADR 0052, agents/architecture.md, task file renamed todo -> review). `git status` is clean.

## Acceptance criteria
1. ADR header states the amendment is Proposed until the human accepts it: MET.
2. architecture.md shows the Thread switch amendment as Proposed (entry 52): MET.
3. ADR names the residual risk (parent `Map` keeps draft text until index page closed or reloaded): MET, line added to the Thread switch bullet.

## Blocking findings
None.

## Non-blocking findings
1. The task file ACs are still unchecked `[ ]`.
2. "Tests: ... see commit" in the Implementation section: the commit message names no test run. Evidence of the doc test run is missing.
3. architecture.md entry 52 wording is a comma splice ("..., the thread-switch amendment is Proposed;"). A clearer form: "thread-switch amendment Proposed".
