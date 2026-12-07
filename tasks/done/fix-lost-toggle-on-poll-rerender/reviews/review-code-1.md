# Code review 1 (agents/REVIEW_CODE.md): fix-lost-toggle-on-poll-rerender

- Comments: no new code comments in the diff. The only added prose is the template version changelog entry (v67), which follows the existing convention in that header. Names (`commitLiveCollapse`, `commitLiveCollapseIn`) describe the behaviour; no rename needed. CONTEXT.md: no new term needed.
- Magic constants: none added. The test uses named module constants (`RERENDER_MARKER`, `CLICK_AND_RERENDER_SCRIPT`) and reuses `COLLAPSE_KEY_PREFIX`.
- Docs: `agents/ui-inventory.md` 12.1 (Collapse/expand persistence) describes the new helper and where it runs: in sync. `agents/coop-api.md`: no API change, in sync. `agents/architecture.md` flags: no change. Template version bumped 66 -> 67 (merge agent renumbers).
- Refactor quality: the old inline handler body moved unchanged into `commitLiveCollapse`; the handler is a one-liner. No duplicate logic.
- XSS pattern: no new `innerHTML` use with unsanitized data. `commitLiveCollapse` writes only `dataset` values into localStorage JSON; no html is built.
- Test name: `..._adr_none`, matches the task's `adr: []` and the file's convention.
- Minor, not blocking: no test case for `selectSectionTab` (same helper).
- Pre-existing DEBUG blocks near the changed line in `renderSectionsInto` are not part of this change.

Verdict: APPROVED
