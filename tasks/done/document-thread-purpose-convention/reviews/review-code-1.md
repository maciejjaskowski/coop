# Code review 1: document-thread-purpose-convention (commit 6c4ff1f)

Verdict: APPROVED

## Checks (agents/REVIEW_CODE.md)
- Code comments: the new test has a module docstring only; no inline comments. OK.
- Magic constants: RULE is a named constant shared by both tests. No config values involved. OK.
- agents/coop-api.md in sync with code: the rule matches `purposeLineOf()` in `_template/doc.html` (first non-empty, non-heading line, markdown cleaned; falls back to first line). The example note (heading, then one sentence) yields the stated purpose. OK.
- agents/architecture.md flags: not touched, no code change. OK.
- Test file name vs ADR: no ADR involved (task has `adr: []`), so a feature-named file is right.
- CONTEXT.md language: "Thread bar" and "purpose line" kept. The wording "shared note" is the canonical term. OK.
- Duplication: the rule sentence is in SKILL.md and agents/coop-api.md. The task requires identical wording, so this is intended.

## Test robustness
- Two tests: `/api/instructions` text contains RULE; `agents/coop-api.md` (whitespace-normalised) contains RULE.
- Whitespace normalisation on the md file means line re-wrapping will not break it. Good.
- Not brittle in a harmful way: the exact sentence is the contract ("same wording"). A wording change must be made in 3 places (2 docs, 1 test); the failure message points to the missing doc. Acceptable.
- The `/api/instructions` assertion is not normalised. It passes now because the SKILL.md line is single-line. Low risk; optional hardening: apply the same `" ".join(text.split())` there.
- Pi bridge text: justified as unchanged (it only points to `/api/agents.md`, served from coop-api.md). Covered transitively.
- UI criterion: existing `tests/ui/test_sticky_thread_header_and_toc_scroll_spy.py` already uses a heading + plain sentence note. Accepted.

## Minor, non-blocking
1. CONTEXT.md "Thread bar" and agents/prd.md edits produce very long lines compared with the wrapped neighbours. Re-wrap for style.
2. agents/prd.md sentence is now long and nested (two parentheticals). Consider splitting into two sentences.
3. Task file acceptance checkboxes are still unticked; tick them when moving to done.
4. `_template/doc.html` header comment still says "first non-empty line of the shared note" (v54 note, history entry; leave as is, it is a changelog).

No blocking findings.
