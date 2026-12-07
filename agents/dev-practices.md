# Dev Practices

Checklist for a code reviewer. 
The rules are to keep the code quality high and minimize errors while coding. 
Keep it short.


This describes the **target state** reviewers should hold code to — not necessarily what any given codebase (including this one) already does everywhere.

## Module structure
- **Deep modules.** Few, well-chosen public entry points; internals stay hidden behind them.
- **Directory modules expose their API only through `__init__.py`** — nothing outside the directory imports a submodule directly. Enforced by a linter.
- **Single-file modules expose their API only through names not prefixed with `_`** — anything starting with `_` is private and must never be imported from outside the file. Enforced by a linter.

## Typing & validation
- **Type-checked with `ty`** (Astral's type checker). Enforced via pre-commit.
- **No cross-module private use.** A module never reads or imports a `_private` name of another module. Enforced via pre-commit (`no-cross-module-private-use`, see `agents/TESTING.md`).
- **Use pydantic `BaseModel`, not raw dicts/lists**, for structured data crossing a function or module boundary.

## Dependency wiring
- **Dependency injection, not parameter drilling.** Don't thread a parameter through several call levels just so a deeper function can use it. Instead, give the system a dedicated wiring point (constructed per request or per system) that assembles dependencies and hands them to the code that needs them directly. Enforced by a small custom AST-based pre-commit check that flags parameters re-passed unchanged beyond N call levels — no mainstream linter has a "parameter drilling depth" rule, so this is a bespoke script, not an off-the-shelf tool.

## Config
- **Never read environment variables directly.** All env access goes through a config object/module.

## Code clarity & error handling
- **Code is self-documenting.** Intent must be clear from names and structure, not from comments explaining what the code does.
- **Don't catch exceptions just to silence them.** A `try/except` must do something — log, convert, retry, or recover.

## Organization
- **Keep business logic together.** Don't scatter one piece of domain logic across unrelated modules/layers.

## Message catalog
- **`t()` returns plain text.** Escape at the `innerHTML` insertion with `escapeHtml`, and escape params that hold user text, or use `textContent` or escaped `data-*` attributes (ADR 0051). `tHtmlParams()` escapes the catalog text only: its HTML params must be escaped by the caller.

## Language
- **Use `CONTEXT.md`'s ubiquitous language.** Names in code should match the terms defined there, not ad-hoc synonyms.

## Task priority
- **Every file in `tasks/todo/` has `priority: P1|P2|P3|blocked` in its yaml preamble.** P1 = a new feature, or a defect that a user meets in a working user-facing feature (UI bug, wrong behaviour or text, accessibility defect that blocks use). P2 = reliability, tests, docs, hardening, and nits in code or tests. P3 = contrast and touch-target polish and cosmetic layout nits. `blocked` = waits on a human decision (not a task that only edits a document a human later accepts). `severity` is review severity and is not the priority.
- **`tasks/prioritized.csv` is generated.** Do not edit it by hand. Run `python scripts/gen_prioritized_csv.py` after adding, removing or re-prioritising a todo file; `--check` exits non-zero when the CSV is stale. Order: P1, P2, P3, blocked last; stable within a priority; new tasks append alphabetically.

## Line length of wrapped documentation
- **Wrap new markdown passages at 85 columns and template header history entries at 100.** The limits (`MAX_MARKDOWN_LINE_LENGTH = 85`, `MAX_TEMPLATE_HISTORY_LINE_LENGTH = 100` in `tests/test_0017_sent_comment_documentation_is_wrapped.py`) follow the lines of the wrapped neighbours of those passages, so a new passage reads like the text around it. They are not a project-wide rule; the owner may choose other numbers.
