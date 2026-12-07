# Code review 1: hand-over-thread-to-a-fresh-agent (commit cfbd794), per agents/REVIEW_CODE.md

Verdict: CHANGES REQUESTED (small items 1 and 2).

Checks:
- Comments in code: FAIL, see 1.
- Magic constants: mostly OK, see 2.
- agents/coop-api.md: in sync (request line, answer, onboarding, state field, config key and env, timeout default).
- agents/architecture.md configuration section: in sync (`hand_over.timeout_seconds`).
- agents/ui-inventory.md: in sync (ids, data attributes, states, 44 px).
- CONTEXT.md: "Hand-over" term added; code uses the term. OK.
- tach.toml: `hand_over` depends on models and storage only; routes_docs and app depend on it. OK. No private (underscore) cross-module imports; hand_over uses public storage names.
- Test names: files and functions carry `0056`, ADR 0056 exists. OK.
- XSS: all new DOM built with `createElement`, `textContent`, `dataset`; status text via `textContent`; onboarding value set through `.value` of a textarea. No `innerHTML`. OK.
- Onboarding command injection: `doc` is validated through `load_doc_state` (an existing slug) before use, so the interpolated JSON snippet cannot break; the command is plain text in a textarea, never HTML. The base URL comes from the request Host header; a forged Host only changes text the same caller receives. Low risk; no change required.
- Run: backend 455, scripts 111, bridges 91 passed; UI file 8 passed.

Findings:
1. Comments in code. `_template/doc.html` adds two `//` comments ("// ADR 0056: hand-over controls..." and "// #hand-over-actions is rebuilt only when its key changes..."). The rule allows only the template history block. Rename instead: for example `renderHandOver` pieces named `rebuildHandOverActionsWhenKeyChanges`, `handOverActionsKey` already carries the idea; delete both comments. Also the module docstring of `hand_over.py` and the two model docstrings (`HandOverRequestLine`, `HandOverAnswerLine`, plus two request-body docstrings) are comments in spirit. They copy the existing style in models.py, so this is a repo-wide issue; if the reviewer policy is strict, remove them and put the two-line-lines concept in CONTEXT.md (already there). Decide with the owner; at least remove the two JS comments.
2. Magic constant: `HAND_OVER_COPIED_MS = 1500` is named but hardcoded in the template; policy says config.yaml with env override. Existing template constants may follow another pattern (drafts debounce is in config); align: move to a config key or confirm the template-constants exception. Small.
3. The template history block closing `-->` moved onto its own line with a trailing space on the previous line (`...slate-800. `). Cosmetic; remove the trailing space.
4. `hand_over.py` defines `REQUEST_TEXT` as a hardcoded English instruction embedded in the stored Control line (also snapshots `shared_note` like tag_request). Fine, but the text is not in the catalog; acceptable because it is for the agent, not the owner.
5. `start_hand_over` uses `not bool(x)`; `not x` is enough (style only).
