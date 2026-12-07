# Code (docs) review 1: fix-ui-inventory-default-section-reload-text (commit e57df43)

- Diff touches only agents/ui-inventory.md (Defaults bullet), agents/prd.md 4.2.15, the task file, tasks/prioritized.csv. No code change. OK.
- Docs agree on the main claim (stays collapsed on reload while stored state is collapsed; dot unless auto-open; summary, ToC, Draft, Expand all open it). prd lists 4 openers, inventory 6+; acceptable only if prd does not claim a closed list (feature review defect 2).
- Consistent with agents/ui-inventory.md 12.1 (applyCollapse text, line 627) and `_template/doc.html` header comments (lines 564, 575). No conflict.
- Grep for other docs on the reload default (`default-collapsed`, `untouched`, `Click to add a comment`, General/Artifacts with collapse/reload) in agents/, CONTEXT.md, README: no other mention found.
- Wording: the comment is not part of `contentKeyOf()`, so "(comment, reply, item, tab)" and "after a comment or reply arrives ... updated dot" are inexact (feature review defect 1).
- Casing: "Draft" capitalised in inventory, "draft" lowercase in prd; follow CONTEXT.md.
- Tests: none run (playwright missing in shared venv); read-through only, as the task test plan says.

Verdict: CHANGES REQUESTED
