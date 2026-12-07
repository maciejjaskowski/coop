# Feature review 1: fix-ui-inventory-default-section-reload-text (commit e57df43)

## Claims checked against `_template/doc.html`
- Task text "any change opens a default section" is wrong. `applyCollapse()` (line 2651): a stored entry wins; when `seen !== contentKey` and the section is collapsed and auto-open is off, only the dot shows (`updated = true`); it opens only with "Auto-open on new reply" on. Implementer is right. CONFIRMED.
- First render stores the collapsed default (`state[id] = { collapsed, seen }`, line 2662). CONFIRMED.
- Openers, each found in code:
  - summary click: native details toggle, stored by the `toggle` listener (2678). CONFIRMED.
  - ToC click: `scrollToSection()` line 3356 (also `#toc-select` onchange). CONFIRMED.
  - `restoreDrafts()` line 4091. CONFIRMED.
  - change diff: line 1854. CONFIRMED.
  - search hit: `openAncestorDetails()` lines 1992 and 2011. CONFIRMED.
  - Expand all: `setSectionsCollapsed(false, ...)` line 2769. CONFIRMED.
  - auto-open on reply: lines 2668-2674. CONFIRMED.

## Runtime check
NOT RUN. The tests/ui conftest needs `playwright`; the shared `.venv` (symlink to `../upgrade/.venv`) has no `playwright`, so hub-fixture tests skip. A further probe for another environment was blocked by the permission classifier, and I did not install packages. The verdict rests on code reading. A throwaway test was written (reload stays collapsed, reply shows dot, auto-open opens, summary, ToC, Expand all, draft restore, search hit) but never executed; it was removed from the worktree (git status clean).

## Defects
1. Inaccurate: docs say a comment (and "change (comment, reply, item, tab)") shows the updated dot or opens with auto-open. `contentKeyOf()` (line 2638) hashes only `html`, reply ids, `items`, `tabs`. An owner comment is NOT in the key, so a comment alone gives no dot and no auto-open. ui-inventory.md (~lines 341-345) and prd.md 4.2.15 ("even after a comment or reply arrives ... it then shows the updated dot") must say reply, item or tab, not comment. A comment still keeps the section collapsed on reload (stored state wins), which is true.
2. prd.md says "Four things open it" as a closed list, but search hit and change diff also open it (the inventory lists them). Add them, or write "among others" / drop the count. Inventory having more openers than the PRD is fine in principle (PRD is owner-facing), but a closed count that is false is not.

Verdict: CHANGES REQUESTED
