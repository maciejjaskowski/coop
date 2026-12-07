# Code review 1: raise-auto-open-checkbox-touch-target (ff40946)

Checked against agents/REVIEW_CODE.md.
- Code comments: none in the test file or in the template markup. The only added comment text is in the template version-history block (v84 entry), which is allowed.
- Magic constants: test file uses named constants (PHONE_VIEWPORT, TOUCH_TARGET_PHONE_PX, DESKTOP_LABEL_HEIGHT_PX, ids). The CSS uses `var(--touch-target-phone)`, as the sibling buttons do. No new config needed.
- Docs sync: `agents/ui-inventory.md` toolbar section documents the label, id, v84 and the 768 px limit. `agents/coop-api.md` and architecture implementation flags are not affected (no API or flag change).
- Test names: task is `adr: none`, so no ADR-numbered file name is required. `test_auto_open_checkbox_touch_target.py` matches the task slug and sits beside `test_toolbar_button_touch_targets.py`.
- Mutation: removing the max-md classes on a temp archive copy fails the 375 and 767 tests.
- Style: new label id is kebab-case like its siblings; test helper `label_box` is small and clear.

Non-blocking:
1. Stale version risk: v84 here vs v83 on upgrade. The merge agent renumbers; also fix the "template v84" mention in `agents/ui-inventory.md` line ~401 and the template comment then.
2. Exactly 768 px keeps desktop size (owner-pending).

APPROVED
