# Feature review 1: i18n-guard-tests

Verdict: CHANGES REQUESTED

Checks: full suite 665 passed; scripts 170 passed, 2 failed (stale CSV, expected); tach OK. UI review N/A.

Mutation checks (minimal copy in a temp dir, each twice, dir deleted; real worktree untouched):
- Literal text node, literal attribute (HTML and in a JS template), `.textContent`, single-quoted `.title`, `confirm()`, `setAttribute("title", ...)`, concatenation start (`"Saved " + n`), `innerHTML = "<b>Hello</b>"`: guard fails each time.
- `t()` call, `${...}`, `{{X}}`, `&times;`: guard passes.
- Baseline on the current template: no false positive.

Findings
1. (medium, false negative) A literal inside a nested template literal is not seen. `INTERPOLATION` removes the whole `${...}` first, so a text node inside conditional markup such as `${ok ? `<b>Hello</b>` : ""}` passes. Real case: line 2049 of `_template/doc.html` (`${a.scope === "doc" ? `<button ...>${tHtml("action.promote")}</button>` : ""}`). Replacing `${tHtml("action.promote")}` with `Promote` there leaves the guard green (2 runs). The same markup outside `${...}` (line 2050) is caught. Fix: scan the inner template literal of a conditional interpolation too, and add a self-test with a nested conditional. At minimum, document the gap.
2. (low) `## Implementation` Limitations name only concatenation and backtick gaps. Finding 1 is a third, more common gap. Name it.
3. (low) Acceptance criterion 1 (key sets differ) is met by existing tests, not new ones; the report says so. I did not re-run the "key in en only" mutation (out of the diff). Accepted.
4. (info) Overlap with `tests/test_0054_no_dynamic_literals.py` (fixed list) is fine: that one is a regression list, this one is a rule-based scan.

The rule in `agents/TESTING.md` "Message catalog guards" matches the code (sinks list matches `VISIBLE_PROPERTY_ASSIGNMENT`).
