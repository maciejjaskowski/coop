# Code review 1: fit-tag-editor-popover-at-375 (c2a27e3)

Verdict: CHANGES REQUESTED

## Checked and OK
- Template version: upgrade has v75, branch has v76 (max+1), changelog line added.
- `agents/ui-inventory.md` is in sync with the new classes.
- Backend suite: 359 passed, 1 skipped.
- `src/interactive_docs.egg-info/` is untracked and not in the commit.
- Test file name `test_0051_...` matches ADR 0051. No code comments. No new XSS risk: only static classes were added, section id is still escaped.
- Tailwind CDN supports `max-md:`.

## Findings
1. (minor, must fix) Magic number in `tests/ui/test_0051_tag_editor_popover_fit.py` line 47: `224` is the pixel value of `w-56`. Name it, for example `POPOVER_WIDTH_PX = 224` next to the other constants, or compute it from the page.
2. (nit, optional) Test docstring at the top of the new test file is prose. Other tests may do the same; keep it only if they do.
3. (nit, optional) No automated test checks the popover is still inside the viewport when the section sits near the bottom at 375 px (`top-auto` uses the static position). Screenshots cover the happy case only.
