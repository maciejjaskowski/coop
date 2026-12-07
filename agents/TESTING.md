# Testing Strategy

This doc tells a future agent (or the owner) how to write and judge tests for
the interactive-doc hub. It is a rules reference, not an essay — if a rule
isn't here, don't assume it; raise it with the owner first.

## Goals

- Keep the tests fast.
- Passing tests means the system works.
- Functional tests reflect the features described in the ADRs, and link to
  the ADR they test.
- the test files are named after adr's not after function or classes.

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

### UI test environment

- Playwright lives only in `/tmp/claude/pw` (a venv outside the repo). The
  worktree `.venv` does not have it. Use `scripts/ui_review_env.sh`; it sets
  `PYTHONPATH=<worktree>/.venv/lib/python3.13/site-packages:<worktree>/src` and
  runs `/tmp/claude/pw/bin/python`. Run it with the sandbox off.
- `scripts/ui_review_env.sh --help` prints the full usage. Subcommands:
  - `run <pytest args>`: runs `pytest -m ui <args>` of the current worktree.
    Run one test file at a time. `-m ui` is always added. It waits while 3 UI
    runs already run system-wide (`pgrep -f`, counting only commands that start
    with the Playwright python) and refuses after
    `UI_REVIEW_WAIT_TIMEOUT_SECONDS` (default 600). The limit is advisory: two
    starts at the same moment can both pass. If `pgrep` cannot list processes
    (sandbox on), the script fails; run it with the sandbox off.
  - `python <script>`: runs an ad-hoc Playwright script with the same
    environment.
  - `free-port`: prints a free local port.
  - `check`: verifies that playwright imports and a browser launches (bundled
    chromium, else Chrome). If not, it prints the one-time install commands. It
    installs nothing.
  - `new-worktree <task>`: runs `git worktree add <absolute path> -b
    task/<task> upgrade` and links `.venv` to the `upgrade` worktree. It assumes
    a sibling layout: the new worktree goes next to the current one
    (`coop-worktrees/<task>`) and a sibling `upgrade/.venv` must exist.
    `<task>` may contain only letters, digits, `.`, `_` and `-`. Usage errors
    exit 2.
- Tunable through environment variables: `UI_REVIEW_PW_PYTHON`,
  `UI_REVIEW_MAX_RUNS`, `UI_REVIEW_WAIT_TIMEOUT_SECONDS`,
  `UI_REVIEW_POLL_SECONDS`, `UI_REVIEW_BASE_BRANCH`, `UI_REVIEW_RUN_PATTERN`.
- The script has its own fast tests in `scripts/test_ui_review_env.py`, outside
  the main suite. They need no browser. Run them with
  `.venv/bin/python -m pytest scripts/test_ui_review_env.py`.
  The pattern escaping uses a POSIX bracket expression. The test
  `test_run_pattern_counts_runs_of_a_python_path_with_regex_special_characters`
  runs it with whichever `sed` the host has, so run the script tests once on a
  GNU `sed` host (Linux) to check GNU behaviour; macOS BSD `sed` is verified.
- If the sandbox blocks `TMPDIR` or `mktemp`, run the script with the sandbox
  off; do not work around it.

### Cross-module private-use guard

- No module may read a `_private` name of another module or import one. This
  is checked by `scripts/check_no_cross_module_private_use.py`, an `ast` scan
  of `src/interactive_docs/`, `tests/` and `scripts/`. It also catches chained
  access (`interactive_docs.storage._x`) and relative imports
  (`from .storage import _x`). It runs as the always-run
  pre-commit hook `no-cross-module-private-use`, not in pytest, because the
  scan takes longer than the 0.1s speed budget.
- The repo has no CI workflow. Run the same check anywhere with
  `python3 scripts/check_no_cross_module_private_use.py` (or
  `pre-commit run no-cross-module-private-use --all-files`); it exits
  non-zero and lists the violations.
- The script has its own fast tests in
  `scripts/test_check_no_cross_module_private_use.py`, outside the main suite.
  Run them with
  `.venv/bin/python -m pytest scripts/test_check_no_cross_module_private_use.py`;
  there is one case per gap.

### Browser layout tests

- Layout tests that need a real browser live in `tests/ui/` and carry the
  `ui` marker. The default run deselects them (`-m "not ui"`) because they
  exceed the 0.1s budget. Run them with `pytest -m ui` with Playwright
  available; they skip when Playwright is missing, or when neither the
  bundled Chromium nor Chrome (`channel="chrome"`) is installed.
- `tests/ui/conftest.py` holds the shared fixtures. Do not define a hub or a
  browser launch in a test file.
  - `hub`: starts the app with uvicorn in a thread on an ephemeral port, with
    `storage.DATA_DIR` set to the test tmp dir. `hub.url` is the base URL;
    `hub.stop()` and `hub.start()` restart it on the same port.
  - `browser`: launches bundled Chromium, falls back to Chrome.
  - `viewport`: default 1280x720. Override it in a test module to change the size.
  - `page`: a new page of `browser` with the `viewport` size, with `hub` running.
- `tests/ui/seeding.py` holds the shared seeding helpers. Do not redefine them
  in a test file.
  - `COMMENT_BOX` and `VISIBLE_COMMENT_BOX`: selectors of the comment box.
  - `seed_doc(doc_title, section_titles, section_html)`: creates a doc and posts
    one section per title; returns the slug.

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

### Message catalog guards

- `tests/test_0054_catalog_keys.py` fails when the key set of `pl` differs from
  `en` in `MESSAGE_CATALOGS` of `_template/doc.html`, when the page uses a key the
  English catalog lacks, or when an English key is unused.
  `tests/test_0054_server_rendered_catalog.py` does the same for
  `_template/messages/<language>.json`.
- `tests/test_0054_no_hard_coded_visible_strings.py` scans `_template/doc.html`
  outside `MESSAGE_CATALOGS` (HTML and JS comments, `<style>` and `{{...}}`
  placeholders removed) for a user-visible literal. A literal is any of: a
  markup text node that has two or more letters (outside `${...}` and entities such
  as `&times;`); a `title`, `aria-label`, `placeholder` or `alt` attribute with
  letters in its value (use `data-i18n-*`); a string assigned to `.textContent`,
  `.innerText`, `.title`, `.placeholder`, `.ariaLabel` or `.alt`, or passed to
  `alert`, `confirm`, `prompt` or `setAttribute` of those attributes. The fix is
  a catalog key read through `t()`, `tHtml()` or `data-i18n-*`. Free text that
  the owner or the agent writes is not in scope. A literal inside a nested
  conditional template literal (`${ok ? `<b>text</b>` : ""}`) is scanned too.
  Known gaps: a literal built by concatenation outside the listed sinks, text
  in a JS string that holds a backtick, and a literal passed through a helper
  that sets the text.

### Concurrency

- The `write_lock` concurrency test is a single fast in-process two-thread
  test (two threads racing a write, asserting the lock serializes them) —
  not a multi-process or stress test. Ties to
  [0005](../adr/0005-single-shared-server-process.md) (one process, one lock,
  single-user scale — a stress test would test a scale this system doesn't
  target).
