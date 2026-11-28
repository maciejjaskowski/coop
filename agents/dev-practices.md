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

## Language
- **Use `CONTEXT.md`'s ubiquitous language.** Names in code should match the terms defined there, not ad-hoc synonyms.
