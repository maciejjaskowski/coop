# Testing Strategy

This doc tells a future agent (or the owner) how to write and judge tests for
the interactive-doc hub. It is a rules reference, not an essay — if a rule
isn't here, don't assume it; raise it with the owner first.

## Goals

- Keep the tests fast.
- Passing tests means the system works.
- Functional tests reflect the features described in the ADRs, and link to
  the ADR they test.

## Means

### Speed

- Precommit measures the execution time of every test. Any test over 0.1s is
  flagged.

### Separation

- UI tests and backend tests stay in separate suites/files, with exactly one
  exception: one smoke test is allowed to touch both.
- The smoke test drives the real two-write flow end to end (see
  [0001](../adr/0001-separate-state-json-from-doc-html.md)):
  1. POST a comment.
  2. Confirm it lands within one poll.
  3. Simulate the second `state.json` write (the agent's reaction).
  4. Confirm the next poll reflects it.

### Faking vs mocking

- Feature tests fake only the minimal parts needed; mock only where nothing
  else works.
- Always mock/fake LLM execution.
  - **Open question (unresolved, flag for owner):** `server.py` currently has
    no in-process LLM call to mock — Claude Code acts via direct file edits
    and `comments.jsonl`, not an API call made by the server. This rule may
    need the owner to clarify what it's meant to cover, or it may apply to a
    future/different component. Do not silently drop this rule or silently
    treat it as already satisfied.

### Real I/O for storage

- `state.json` and `comments.jsonl` are exercised as real files in a tmp dir
  — never mock file I/O for them. Ties to
  [0001](../adr/0001-separate-state-json-from-doc-html.md) (single-writer
  discipline per file only holds if tests touch real files) and
  [0014](../adr/0014-json-files-as-storage.md) (storage is plain files on disk,
  so a test that mocks I/O isn't testing the actual storage model).

### Append-only invariant

- Assert `comments.jsonl` only ever grows: a test that appends must assert
  the file's prior lines are byte-identical afterward (no line is ever
  rewritten). Ties to [0006](../adr/0006-comments-jsonl-append-only-one-way.md).

### Version-bump invariant

- Assert the exact `version` delta per write path:
  - A plain edit (one write) bumps `version` by exactly +1.
  - A comment reaction (the two-write protocol) bumps `version` by exactly
    +2 overall.
  - Ties to [0004](../adr/0004-two-write-comment-reply-protocol.md) (two writes,
    two bumps) and [0003](../adr/0003-whole-doc-version-field.md) (single
    whole-doc counter, bumped by exactly one writer).

### Standalone operational scripts

- `scripts/collect_metrics.py` and `scripts/metrics_common.py` (implementing
  [0027](../adr/0027-polling-metrics-collector-no-hub-hook.md)) are
  cron-scheduled, not harness-invoked, and have their own test file
  (`scripts/test_collect_metrics.py`) outside this directory's suite — not
  code `server.py` or its tests import or exercise. `.claude/hooks/` carries
  no metrics-related scripts at all; that mechanism was obsoleted by 0027.

### Server binding

- Test server instances always bind to an ephemeral port (`127.0.0.1:0`),
  never the real `7010`. Ties to
  [0005](../adr/0005-single-shared-server-process.md) (one shared process on one
  real port — tests must not collide with or depend on it) and
  [0008](../adr/0008-no-auth-localhost-only.md) (localhost-only binding is part
  of what's under test; don't bind elsewhere, and don't hardcode the
  production port).

### ADR traceability

- Every functional test's name or docstring cites the ADR number(s) it
  covers (e.g. "ADR 0006").
- A precommit check flags any ADR with `Status: Accepted` that has zero
  referencing test.

### Concurrency

- The `_write_lock` concurrency test is a single fast in-process two-thread
  test (two threads racing a write, asserting the lock serializes them) —
  not a multi-process or stress test. Ties to
  [0005](../adr/0005-single-shared-server-process.md) (one process, one lock,
  single-user scale — a stress test would test a scale this system doesn't
  target).
