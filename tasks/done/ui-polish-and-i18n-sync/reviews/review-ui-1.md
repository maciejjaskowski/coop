# UI review 1: ui-polish-and-i18n-sync (commit 5498247, announce-instruction-limit-hint-and-describe-new-variant-button)

Verdict: APPROVED

Method: real Chromium (Playwright, `scripts/ui_review_env.sh run`), 20 variants stored by API, panel opened in en and pl at 1440, 1280, 768 and 375 px. Raw data: `screenshots-ui1/results.jsonl`. Screenshots: `screenshots-ui1/limit-<lang>-<width>.png` (at the limit) and `below-<lang>-<width>.png` (19 variants).

Results (all 8 combinations identical unless noted)
- Hint `#instr-limit-hint` visible, `role=status`, text "Limit reached: at most 20 variants" / "Osiągnięto limit: najwyżej 20 wariantów".
- Contrast 10.35:1 (needs 4.5:1).
- No horizontal overflow; hint box inside viewport (e.g. x 25, width 325 at 375 px).
- `#instr-new` is disabled and has `aria-describedby="instr-limit-hint"`; the id resolves to the hint text.
- Below the limit (19 variants): no `aria-describedby`, no hint element, button enabled.
- Touch target of New variant: 44 px high at 768 and 375 (width 93 en, 102 pl); 24 px high at 1280 and 1440 (meets the 24 px desktop rule).
- Focus visible: the focused control (variant picker after Tab) has a 2 px solid outline. The disabled New variant button cannot take focus by design.
- Test run: `tests/ui/test_0056_agent_instructions_editor.py` 32 passed.
- Template v131 claimed by the batch was renumbered to v133 at merge (upgrade is at v132).

Findings
1. (Nit, no change needed) A live region created together with its text is not announced by every screen reader. The task asks for `role=status` on the new element, so this follows the task. A human screen reader check stays open (already listed in the task file).
2. (Nit, no change needed) A disabled button is not focusable, so the `aria-describedby` helps only browse-mode readers. This is a known limit of the disabled state and matches the acceptance criteria.

No blocking findings.

Cleanup: temporary test file and temp dirs removed; no code edited; nothing committed.
