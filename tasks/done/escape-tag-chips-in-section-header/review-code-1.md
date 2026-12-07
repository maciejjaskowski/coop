# Code review 1: escape-tag-chips-in-section-header (HEAD 59b3646)

Verdict: CHANGES REQUESTED (one doc fix, rest minor)

## Checks run
- Backend: `.venv/bin/python -m pytest -q -p no:tach` -> 308 passed, 1 skipped.
- UI: `tests/ui/test_0051_hostile_tags.py` -> 2 passed in 7.2s (setup ~2s, calls 1.3s each). Within budget.
- Fix: `tagChips` now uses `escapeHtml(t)`; `tagChipsOrPending` calls `tagChips`, so pending echo is covered. ToC chip (doc.html ~3595) already escaped. `tagColor(t)` returns fixed class strings only. Edit is correct and minimal.
- Template version 62 in header and changelog: OK.
- No code comments added, no magic constants (test constants are named), no private cross-file imports. Test file name matches ADR 0051 (`test_0051_*`).
- ADR 0051: bullet edited accurately (still-open item for tag chips removed, version 62 named), Status line unchanged (Accepted).
- Task file: `ui_principle: No surprises`, `adr: [0051]`, `severity: high`, `findings: []` are valid. prioritized.csv row removed correctly.
- coop-api.md / architecture.md: no API or flag change, no sync needed.

## Findings (ranked)
1. MAJOR (docs): `agents/ui-inventory.md` entry is in the wrong section. It was added under 4.2 Tabs ("Not carried forward"), but tag chips belong in `## 9. Tags` (line ~511, bullet about `tagChips()`/`tagColor()`). Move the bullet to section 9, or extend the existing first bullet there. Tabs section has no relation to tag chips.
2. MINOR (test robustness): CHIPS selector `#columns span.rounded-full:not(:has-text('Seen by'))` is coupled to Tailwind class names and to the "Seen by Claude" label text. Prefer a stable hook (e.g. a `data-tag-chip` attribute, or scope to the header element) if the template can carry one; at minimum name why the exclusion exists via the constant name (e.g. `NON_TAG_CHIP_TEXT`).
3. MINOR (test timing): `assert_nothing_executed` uses a fixed `wait_for_timeout(500)`. The onerror of a broken image is fast and the tests proved red without the fix, so flake risk is low, but a deterministic wait (e.g. wait for the `img` load/error event, or `page.wait_for_function` on chip render plus `requestAnimationFrame`) is cleaner. Not blocking.
4. NIT (test): the second test repeats the locator `form[id^='tag-editor-'] input[type=text]` twice; extract a constant. The pending test only asserts `HOSTILE_TAGS[0]` and does not assert the attribute-breakout tag in the pending path (acceptable, same function).
5. NIT: test asserts text equality of chips against raw hostile tags, which is real behaviour (innerText shows the markup as text) plus zero injected `img/[onerror]/[onfocus]` elements and flags unset. Good coverage; both flags are checked.
