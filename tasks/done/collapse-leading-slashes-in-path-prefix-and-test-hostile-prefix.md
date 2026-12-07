---
ui_principle: No surprises
adr: []
findings: []
severity: medium
---

# Collapse leading slashes in PATH_PREFIX and test a hostile prefix

## Problem
A page path that starts with `//host/...` gives `PATH_PREFIX = "//host"`, so fetches, the `document.write` script tags and links go to another origin (a script load runs code). The hub answers 404 for such paths, so a reverse proxy that serves `//x/` as the page is needed; likelihood is low, impact is high. No test covers a prefix with markup characters. Found in the feature review 1 of make-api-fetches-prefix-aware (findings 1 and 2).

## Acceptance criteria
- [ ] `PATH_PREFIX` never starts with two slashes in `index.html`, `archive.html` and `_template/doc.html` (collapse leading slashes to one).
- [ ] A UI test mounts the hub at a prefix with `"><img src=x onerror=alert(1)>` and asserts no injected `img[src=x]`, no dialog, and that `escapeHtml` is a function.
- [ ] A UI test requests a page whose path starts with `//` and asserts no request goes to another origin.

## Test plan
- UI tests in `tests/ui/test_favicon.py` style (Starlette `Mount`); template version bump for `_template/doc.html`.

## Implementation
- `index.html`, `archive.html`, `_template/doc.html`: new constant `LEADING_SLASHES = /^\/{2,}/`; `PATH_PREFIX` now collapses leading slashes to one before the page file suffix is stripped (so a bare `//` path also gives an empty prefix). Template version 108 with history entry. `agents/ui-inventory.md` updated; `agents/architecture.md` has no path-prefix text, so no change.
- New `tests/ui/test_hostile_path_prefix.py` (6 tests, three pages each): hub mounted at `/"><img src=x onerror=alert(1)>` gives no `img[src=x]`, no dialog, `escapeHtml` is a function, no request to the foreign host; hub served at `//evil.example/x/...` (an ASGI wrapper collapses the leading slashes, like a reverse proxy) sends no request to `evil.example`, and `PATH_PREFIX` equals `/evil.example/x`.
- Tests run: backend 501 passed, `scripts` 138 passed, `scripts/bridges` 102 passed; UI `test_hostile_path_prefix.py` 6 passed, `test_favicon.py` 13 passed.
- Mutation check (git archive copy under `$TMPDIR`, collapse removed from all three pages): the 3 double-slash tests fail, as expected.
- Limits: the markup-prefix test is a regression guard only (the browser percent-encodes the markup in `location.pathname`, so it passes before and after the fix). No screenshots taken. No open questions.

## Review
Round 1: feature APPROVED, code APPROVED, UI APPROVED (screenshots in `tasks/done/collapse-leading-slashes-in-path-prefix-and-test-hostile-prefix/screenshots-ui1/`). Mutation proof: with the collapse removed from all three pages, the 3 double-slash tests fail; reports in `tasks/done/collapse-leading-slashes-in-path-prefix-and-test-hostile-prefix/reviews/`.
Nits (not fixed, became follow-ups): tests cover `//evil.example/x` but not a bare `//` or `///a`; the markup-prefix test could assert the encoded `PATH_PREFIX` and drop the vacuous `FOREIGN_HOST` assertion.
Outcome: merged.
