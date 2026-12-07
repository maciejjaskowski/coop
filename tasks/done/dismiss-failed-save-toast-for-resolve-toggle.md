---
ui_principle: No lost communication
adr: [adr/0053-resolve-section-action.md]
findings: []
severity: low
---

# Dismiss the failed-save toast of the Resolve toggle

## Problem
When saving a Resolve or Unresolve action fails, the message toast (`#resolve-save-error`) stays at the bottom of the viewport until the next Resolve click. At 375 px it is 58 px high and covers a strip of content for as long as it stays. Seen by the UI reviewer of `show-failed-save-message-for-resolve-toggle`.

## Acceptance criteria
- [x] The toast goes away on its own after a stated time, or it has a close control (or both).
- [x] A close control, if added, is at least 44x44 px below 768 px and reachable with the keyboard.
- [x] The message is still visible long enough to read, and a screen reader still announces it (`role=status`).
- [x] The next Resolve click still clears the toast.

## Test plan
- UI test at 375, 768 and 1440 px: fail a save, assert the toast shows, then assert it is gone after the dismiss action or time.

## Implementation
- Template v92 (was v89 before the merge of upgrade) (`_template/doc.html`): `#resolve-save-error` now holds the message and a close button `button.resolve-save-error-dismiss` (label from catalog key `resolve.saveError.dismiss`: Dismiss / Zamknij; glyph x). The message also goes away by itself after `RESOLVE_SAVE_ERROR_VISIBLE_MS` (8 s). `role=status` is unchanged. The next Resolve click clears it (`clearResolveSaveError()`). Message text is set with `textContent` (ADR 0051).
- Close button: 24x24 px minimum, 44x44 px at 768 px and below; it is the only part of the toast that takes clicks (`pointer-events-auto`); it is a native button, so Tab and Enter work.
- `agents/ui-inventory.md` updated.
- Tests: new `tests/ui/test_0053_failed_save_toast_dismiss.py` (6 tests x 375/768/1440: close button, auto-dismiss with a fake clock, target size, keyboard, next click clears, accessible name) - 18 passed. `test_0053_resolve_section_action.py` re-run.
- Screenshots: `tasks/done/dismiss-failed-save-toast-for-resolve-toggle/screenshots/` (toast shown and dismissed at 375/768/1440).
- Known limits: the 8 s value is a named JS constant in the template, not in `config.yaml` (config injection needs backend work, outside the UI directories). Focus is not moved after the close button is used.

## Review
Round 1: feature APPROVED, UI APPROVED (non-blocking findings only), code CHANGES REQUESTED (the 8 s test did not pin the value; no test of the pl label).
Round 2: the implementer fixed both in 0db6eb4. Code APPROVED (mutation checks fail as they should: 8000 -> 5000 fails 3 of 21 tests; hardcoded "Dismiss" fails 3 of 21). Feature APPROVED (regression check). The UI reviewer did not run again (round-2 changes touch tests and one dead line only). Reports in `tasks/done/dismiss-failed-save-toast-for-resolve-toggle/reviews/`; screenshots in `screenshots/`.
Merge: `upgrade` was merged into the branch. `tests/test_0054_catalog_keys.py` KEY_SHAPE now accepts upper-case letters (the key `resolve.saveError.dismiss` was reported as unused). Conflicts: the `_template/doc.html` version header, the changelog and the `MESSAGE_CATALOGS` block (upgrade moved the catalogs to a multi-line form; the `resolve.saveError.dismiss` key was added to both `en` and `pl`). Template version is v92 (upgrade was at v91); `agents/ui-inventory.md` mentions updated.
Non-blocking follow-ups:
- Display timing constants (`RESOLVE_SAVE_ERROR_VISIBLE_MS`, POLL_MS and others) are JS constants, not in `config.yaml`: `move-display-timings-to-config-yaml`.
- After dismiss focus falls to BODY; Escape does not dismiss; message text stays English in pl; the 8 s timer cannot be paused: `focus-and-escape-for-failed-save-toast`.
- Touch targets at exactly 768 px: non-blocking by owner decision ("poprawimy kiedy indziej"). The UI report is not an approval for that point: `align-touch-targets-with-768-rule`.
