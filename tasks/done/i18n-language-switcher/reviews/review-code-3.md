# Code review, round 3: i18n-language-switcher (6088aec)

Backend 361 passed; scripts 87 passed; UI file 14 passed.

Round 2 blocking item (branch behind `upgrade`, v76 clash): FIXED. Template version 79 over the merged parent (v78); the v79 changelog entry sits after v78. `upgrade` has moved on to v81 since; a trial merge conflicts only on the version line and the changelog tail. Renumbering is the merge agent's job: non-blocking.

Checklist
- Comments: none new except the template version-history block. The `//` in `datumKey()` is pre-existing.
- Magic constants: none new. CSS uses `--touch-target-phone` and `--touch-target-compact`; the 768 px media query follows the existing rule; `MIN_READABLE_BAR_TITLE_WIDTH_PX` is named in the test.
- XSS (ADR 0051): button labels use `textContent`; `data-language` is set through `dataset`; the selector uses catalog keys only.
- Docs: `CONTEXT.md` (Language switcher) and `agents/ui-inventory.md` (v79 entry) in sync. `agents/coop-api.md` unaffected (no API change); `agents/architecture.md` has no implementation flag for this.
- Test file `test_0054_language_switcher.py` carries the ADR number and name.
- `tasks/prioritized.csv`: the only change of this branch is the removed `i18n-language-switcher` row. Other differences versus current `upgrade` are later bookkeeping on `upgrade`.
- Forbidden files: none in the diff (template, docs, test, task files, review artifacts).

Verdict: APPROVED
