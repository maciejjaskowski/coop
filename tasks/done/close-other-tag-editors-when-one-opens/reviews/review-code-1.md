# Code review, round 1: close-other-tag-editors-when-one-opens (commit bd77004)

Verdict: APPROVED

Checked against agents/REVIEW_CODE.md.
- Comments: none added in code or tests. The only new comment is the v97 template history entry (allowed).
- Magic constants: the test uses named constants (`RENDER_TIMEOUT_MS`, selectors, `SCREENSHOT_WIDTHS`, `VIEWPORT_HEIGHT`). The JS adds none. Nothing belongs in config.yaml.
- Naming: `closeOpenTagEditors` and `toggleTagEditor` already follow CONTEXT.md. The change is 2 lines and clear.
- agents/ui-inventory.md: tag editor entry updated and in sync (v97, one open at a time).
- agents/coop-api.md and architecture.md flags: not affected (front end only).
- Test naming: `test_0051_one_tag_editor_open.py` sits beside `test_0051_tag_editor_dismiss.py`. The task is `adr: none`, so the numbered prefix follows the sibling test group. Acceptable.
- Tests are red without the change (mutation: 2 failed) and green with it. Sibling dismiss tests (7 passed) and the version tagging test (4 passed) pass.

## Non-blocking
1. Template v97 vs v97 on `upgrade`: the merge agent renumbers.
2. The screenshot test lives in the regular test file, gated by the `TAG_EDITOR_SHOTS` env var. It skips by default, so it is acceptable. It could move out later.
