# Feature review 1: raise-send-button-touch-target (commit 6d6abdc)

Verdict: APPROVED

## Checks
- Touch target principle (agents/REVIEW_UI.md): Send button must be >= 44 px at <= 768 px. Template v66 adds `.send-button` with `min-height/min-width: var(--touch-target-phone)` (44px) in `@media (max-width: 768px)`. Rule matches the principle.
- UI tests, file `tests/ui/test_send_button_visible_at_375.py`, run alone: 5 passed.
- Revert check: temp copy with `_template/doc.html` from 87c93af (before): 1 failed, 4 passed. `test_every_send_button_is_a_phone_touch_target` fails (assert False). New test detects the defect.
- 1280 px: `test_send_button_height_follows_the_comment_box_at_desktop_width` passes; the before and after 1280 screenshots have identical size (85927 bytes). Desktop layout unchanged. Note: this test checks height equals the comment box, not an absolute 38 px. Weaker guard but sufficient, because the rule is inside the phone media query.
- Backend suite `.venv/bin/python -m pytest -q -p no:tach`: 321 passed, 1 skipped (unsandboxed). In the sandbox, 7 tests in `tests/test_token_usage.py` failed; they pass unsandboxed, so this comes from the sandbox, not from the change.
- Template version bumped to 66 with a changelog; `agents/ui-inventory.md` updated.

## Minor (no change needed)
- The `:root` variable and media rule sit between `.reply-evidence` and `.evidence-inert` rules; harmless placement.
- 768 px is a literal (documented in the task).
