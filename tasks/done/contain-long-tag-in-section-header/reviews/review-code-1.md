# Code review 1: contain-long-tag-in-section-header (commit 2a36c1a)

## Checklist
- Comments: no new code comments in `tagChips()` or the test file. The v72 text is the file's existing changelog block. OK.
- Magic constants: the test names every number (`LONG_TAG_LENGTH`, `PHONE_WIDTH`, `DESKTOP_WIDTH`, `SUBPIXEL_TOLERANCE_PX`, `RENDER_TIMEOUT_MS`, `VIEWPORT_HEIGHT`). No server config values added. OK.
- `agents/ui-inventory.md` section 9: the new bullet about `max-w-full break-all` matches the code (`data-tag-chip`, no `whitespace-nowrap`). In sync.
- `agents/coop-api.md` and `agents/architecture.md` flags: no API or flag change. OK.
- XSS (ADR 0051): `tagChips()` still wraps the tag in `escapeHtml(t)`; only the class string changed. `test_0051_hostile_tags.py` passes. A throwaway run with 8 x `<img src=x onerror=alert(1)>` renders as text, no `img` injected, at 375/768/1440. OK.
- Version: header and changelog both say v72; upgrade has v71, so max+1 is right. The version tagging test passes in the full backend run (349 passed, 1 skipped). The merge agent renumbers if another task also takes 72.

## Findings
1. (must fix) TESTING.md: "test files are named after adr's" and "every functional test's name or docstring cites the ADR number(s)". `tests/ui/test_contain_long_tag_in_section_header.py` has no ADR in its name and its docstring cites none, although the task preamble is `adr: [0051]`. Rename to `test_0051_long_tag_containment.py`, or at least add "ADR 0051" to the docstring if the owner accepts feature-named layout files (as `test_contents_panel_layout.py`).
2. (should fix) The second test is vacuous (passes with the fix reverted; see feature review finding 1). Remove or strengthen.
3. (nit) `EDGES_SCRIPT` returns left/right edges, but the variables are named `card_width_before` and `card_width_after`. Rename to `card_edges_before` and `card_edges_after`.

Verdict: CHANGES REQUESTED
