# Code review 1: raise-toolbar-button-touch-targets (e0715c8)

Verdict: CHANGES REQUESTED

Backend suite: `.venv/bin/python -m pytest -q -p no:tach` -> 349 passed, 1 skipped.

## Findings

1. Template version is stale. The branch bumps v71 -> v72, but `upgrade` (ad561c1) is already at v75. Rule: version = max + 1, so this must be v76 with the changelog entry renamed to v76. The task note says "merge agent renumbers", but the rule needs the right number in the commit. Fix: merge `upgrade` into the branch, set the header and changelog to v76, and change "template v72" in `agents/ui-inventory.md` to v76.

## Checked and fine

- No code comments added. The changelog note is the header comment, which is the project way.
- No magic CSS literals in the new classes: they use `--touch-target-phone`. Test constants are named. (The old `min-h-[24px]` is not from this diff.)
- `agents/ui-inventory.md` section 5 documents the five buttons.
- Test file name has no ADR number; the task has `adr: none`, same as `test_send_button_layout.py`. OK.
- No XSS risk: static HTML classes only.
- Tests cover 375, 767, 768, 1440 and no horizontal overflow.
- Task file moved todo -> review, and removed from `tasks/prioritized.csv`.
