# Feature review 1: escape-tag-chips-in-section-header (HEAD 59b3646)

Verdict: APPROVED

## Acceptance criteria
- [x] Tags escaped in every chip renderer. `tagChips` (section header, also used by `tagChipsOrPending` for the pending echo) now uses `escapeHtml(t)`. ToC chip (doc.html ~3595) already escaped. Tag editor input value escaped (line 2055). `tagColor(t)` only returns fixed class strings. index.html renders fixed TAG_LABELS keys with counts from `storage.tag_counts` (fixed standard tags only). archive.html renders only the escaped group name. `#tag-suggestions` datalist is static. Line 2655 only compares tags, no render. No other free-text tag reaches innerHTML/onclick.
- [x] UI test fails without fix, passes with it. With the fix: `tests/ui/test_0051_hostile_tags.py` 2 passed (run with `-m ui`, Playwright from /tmp/claude/pw). With doc.html from 59b3646^ in a temp copy (not the worktree): fails with `AssertionError: __pwn_chip_img` (`1 is None`).
- [x] Template version 62 in header and changelog line (v62 entry present).

## Live check (throwaway hub, port 8271, temp data dir, stopped by PID)
Doc with tags `<img src=x onerror="window.__a=1">` and `" onfocus="window.__b=1" autofocus="`, and a hostile doc title:
- Section header chips and ToC chips show the literal text. Tag editor input holds the literal text. Flags `__a/__b/__t` all undefined, 0 injected img/onerror/onfocus elements, no dialogs.
- `/`, `/index.html`, `/archive.html`: no injection, no script run.
- Pending echo: covered by the second test (passes).

## Backend
`.venv/bin/python -m pytest -q -p no:tach`: 308 passed, 1 skipped.

## Findings
None blocking. Notes (info): the UI test file needs `-m ui` and Playwright on PYTHONPATH (it is skipped in the project venv); version 62 will collide at merge with another branch (expected).
