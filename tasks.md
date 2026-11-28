# Linter & Pre-commit Tasks

Concrete build tasks for the checks described in `dev-practices.md` as "enforced by a linter" but not yet implemented. No codebase/language exists yet in this repo, so tasks below assume **Python** as the target language (matches the `ty` type-checker mention, which is a Python tool). If the eventual codebase uses a different language, re-scope the tool choice accordingly; the check logic (what to flag) still applies.

## 1. Linter: directory modules must only be imported via `__init__.py`

Write a custom lint check (Python script, not an off-the-shelf linter — no mainstream tool has this rule) that walks the codebase's Python files and flags any import statement outside a package directory that reaches into a submodule of that package directly, instead of importing from the package's `__init__.py`.

- Approach: use `ast-grep` or Python's `ast` module to parse every `.py` file's `import` / `from ... import ...` statements.
- A "directory module" = any directory containing an `__init__.py`.
- Violation: a file **outside** directory `pkg/` does `from pkg.submodule import X` or `import pkg.submodule`. Importing `from pkg import X` (resolved via `pkg/__init__.py`) is fine. Imports **within** `pkg/` (sibling submodules importing each other) are not violations — the rule only applies to importers outside the directory.
- Implementation suggestion: a standalone script `scripts/lint_module_boundaries.py` that:
  1. Finds all directories with `__init__.py` under the repo (excluding `.venv`, `node_modules`, etc.).
  2. For each such package `pkg`, finds all `.py` files NOT under `pkg/` that import `pkg.<submodule>` (where `<submodule>` is not the package name itself).
  3. Prints `file:line: forbidden import of pkg.submodule — import from pkg (via __init__.py) instead` for each violation and exits non-zero if any are found.
- Wire into `.pre-commit-config.yaml` as a `local` hook, `language: system`, running on `.py` files.

**Definition of Done:**
- [ ] `scripts/lint_module_boundaries.py` exists and runs standalone (`python scripts/lint_module_boundaries.py`) against the repo.
- [ ] A `local` hook entry added to `.pre-commit-config.yaml` invoking the script on staged `.py` files (`pre-commit-config.yaml` created if it doesn't exist yet).
- [ ] A test fixture pair exists (e.g. under `scripts/tests/fixtures/module_boundaries/`): one violating example (outside file does `from pkg.sub import X`) and one compliant example (outside file does `from pkg import X`).
- [ ] Running the hook/script against the violating fixture fails with a clear message naming the file, line, and offending import.
- [ ] Running the hook/script against the compliant fixture passes (exit code 0).

## 2. Linter: single-file modules must only expose non-`_`-prefixed names

Write a custom lint check that flags any import, from outside a given `.py` file, of a name defined in that file which starts with `_`.

- Approach: use Python's `ast` module (an off-the-shelf linter like `ruff`/`flake8` does not have a cross-file "no importing private names" rule out of the box, so this is bespoke — though check first whether `ruff`'s `--select` has a rule like `A005`/`PLC2701` ("private name import") that already covers this; use it if so instead of writing new code).
- A "single-file module" = any `.py` file that is not an `__init__.py` and not already covered by the directory-module rule above.
- Violation: file `b.py` does `from a import _helper` or `import a; a._helper(...)`, where `_helper` is defined (not just used) in `a.py`.
- Implementation suggestion: `scripts/lint_private_imports.py`:
  1. Parse every `.py` file to find top-level names (functions, classes, variables) starting with `_` (excluding dunders like `__all__`).
  2. Parse every other file's imports; flag any `from <module> import <name>` where `<name>` starts with `_` and is defined at module level in `<module>`.
  3. Print `file:line: forbidden import of private name _helper from module a` and exit non-zero on any violation.
- Wire into `.pre-commit-config.yaml` as a `local` hook (or confirm and configure the equivalent `ruff` rule if found to already exist).

**Definition of Done:**
- [ ] Decision documented at top of the script (or in a comment) on whether an existing `ruff` rule covers this; if yes, `ruff` config added instead of new script and the rest of this checklist adapted to reference the `ruff` rule ID.
- [ ] `scripts/lint_private_imports.py` exists and runs standalone (if no existing linter covers the rule).
- [ ] Hook entry added to `.pre-commit-config.yaml`.
- [ ] Test fixtures created: a violating pair of files (`a.py` defining `_helper`, `b.py` importing `_helper` from `a`) and a compliant pair (`b.py` importing only non-`_` names from `a.py`).
- [ ] Running the check against the violating fixture fails with a message naming file, line, and the private name.
- [ ] Running the check against the compliant fixture passes.

## 3. Pre-commit check: flag parameter drilling beyond N call levels

Implement the bespoke AST-based check proposed in `dev-practices.md`'s "Dependency wiring" section: flag a parameter that is accepted by a function and re-passed unchanged, by name, through more than N call levels before being used, instead of being provided via dependency injection at the point of use.

- Approach: Python `ast` module. No existing linter has a "parameter drilling depth" rule, so this is a new script: `scripts/lint_parameter_drilling.py`.
- Definition of "re-passed unchanged": function `f(x)` calls `g(x)` passing the same parameter `x` (by name, same value, not transformed) as an argument, and `g` in turn calls `h(x)` the same way, and so on.
- Algorithm sketch:
  1. Build a per-file (or per-package) call graph of function definitions and their parameter names.
  2. For each function parameter, trace forward: does this function call another function in the same analysis scope, passing this exact parameter (same name, unmodified) as an argument?
  3. Count the chain length (number of call levels the parameter is threaded through without being used directly in the body, other than being forwarded).
  4. If chain length > N (make N configurable, default suggestion: 2 — i.e. flag drilling through more than 2 intermediate functions), flag the parameter at its origin function with the full call chain in the message.
- Known limitation to note in the script's docstring: static tracing of "same parameter" across dynamic dispatch, `*args`/`**kwargs` forwarding, or renamed parameters is best-effort; false negatives are acceptable, false positives should be minimized by only flagging exact-name same-position forwarding.
- Wire into `.pre-commit-config.yaml` as a `local` hook, `language: system`, running on `.py` files, with N passed as a script argument (e.g. `--max-depth 2`).

**Definition of Done:**
- [ ] `scripts/lint_parameter_drilling.py` exists, accepts a `--max-depth` CLI argument (default 2), and runs standalone against a directory of `.py` files.
- [ ] Hook entry added to `.pre-commit-config.yaml` with the chosen default `--max-depth`.
- [ ] A violating test fixture exists: a chain of 3+ functions each forwarding the same parameter unchanged to the next, ending in a function that uses it.
- [ ] A compliant test fixture exists: either a chain of length <= N, or a case using dependency injection (e.g. the parameter is read from a config/container object at the point of use rather than threaded through call arguments).
- [ ] Running the script against the violating fixture fails, printing the parameter name and the full call chain (file:line for each hop).
- [ ] Running the script against the compliant fixture passes.

## 4. Wire up `ty` type-checking via pre-commit (not yet adopted — prep task)

`dev-practices.md` notes `ty` type-checking is target state, not required yet. This task prepares the pre-commit wiring so it is ready to enable when the team decides to adopt it; do not enforce it repo-wide until a separate decision is made.

- `ty` is Astral's type checker (same org as `ruff`/`uv`), installable via `uv tool install ty` or as a `uv` dependency.
- Add (but keep commented-out or behind a flag) a `local` hook in `.pre-commit-config.yaml`:
  ```yaml
  - repo: local
    hooks:
      - id: ty
        name: ty (type check)
        entry: uvx ty check
        language: system
        types: [python]
        pass_filenames: false
  ```
- Document in a short comment above the hook (or in `dev-practices.md`) that this hook is disabled/commented until the team opts in, and who/what triggers enabling it.

**Definition of Done:**
- [ ] `.pre-commit-config.yaml` contains a `ty` hook definition (commented out, or gated via a `stages: [manual]` entry so it doesn't block commits yet).
- [ ] A comment next to the hook states it is prepared-but-not-enforced, per `dev-practices.md`'s target-state note.
- [ ] Manually running `uvx ty check` (or `pre-commit run ty --hook-stage manual`) against a sample file with an intentional type error produces a failure, confirming the tool works once enabled.
- [ ] Manually running it against a correctly-typed sample file passes.
- [ ] A one-line note added to `dev-practices.md`'s Typing section (or left as a TODO comment in the config) pointing to this task for when `ty` adoption is decided.
