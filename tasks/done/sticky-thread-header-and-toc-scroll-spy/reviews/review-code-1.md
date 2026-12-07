# Code review 1: sticky-thread-header-and-toc-scroll-spy (commit b8fbf16)

Verdict: CHANGES REQUESTED

Checks run
- `.venv/bin/python -m pytest -q -p no:tach`: 276 passed, 1 skipped, 7 failed (all tests/test_token_usage.py, the known sandbox failures).
- UI tests (`-m ui`) could not run: `playwright` is not installed in this venv. UI tests are NOT verified by this review.
- `tach check`: OK. `ty check`: 236 diagnostics repo-wide, 0 mention doc.html or the new test file.
- Template version tag is 57 (above v56 from upgrade). OK.

Merge resolution
- `scheduleDraftSave` oninput is kept on the comment textarea (doc.html:921, with rows="1"); no duplicate.
- `renderMarkdown` use in `sharedNoteSectionHtml` is kept; sanitizer intact; `shared-note-section` class kept.
- `--pinned-note-clearance` is gone; no stale references. Pinned note now sticks at `--thread-bar-height` and feeds `--sticky-clearance`. Sensible.
- test_0017_persist_drafts: `nth(1)` now uses `:visible` because collapsed default sections hide their boxes. Sensible, same assertions, not weakened.
- test_0036_0041: pinned-note top is compared with the thread bar bottom instead of 0. Sensible, same tolerance, not weakened.

Items

1. _template/doc.html:547-555 - The v55 changelog entry (drafts persistence, ADR 0052) was LOST in the merge. It exists in upgrade (ec56c10) and is gone now. Restore it. Also fix ordering: the v57 entry is above v54, and the v54 text sits after v57. Order entries v54, v55, v56 (already at line 442), v57, each with its own "vNN" label.
2. _template/doc.html:550-551 - The v57 entry says the scroll-spy line uses the combined `--sticky-clearance`, but `findCurrentSectionId()` (~line 3380) computes max(thread bar bottom, pinned note bottom) + `SCROLL_SPY_MARGIN_PX`. Fix the changelog and the same claim in agents/ui-inventory.md (Pinned note paragraph, "base of the scroll-spy line").
3. tests/ui/test_sticky_thread_header_and_toc_scroll_spy.py:31 - bare `16` duplicates `SCROLL_SPY_MARGIN_PX`. Name it and interpolate into the JS.
4. tests/ui/test_sticky_thread_header_and_toc_scroll_spy.py:146 (`600`), :188 (`48`), :258 (`> 100`), :246/:263/:276 (`- 1`), and the `0.5` scroll fraction - bare magic numbers. Name them.
5. tests/ui/test_sticky_thread_header_and_toc_scroll_spy.py:17 - `NARROW_VIEWPORT` is defined and never used. Remove it.
6. _template/doc.html CSS - (low) bare `0.5rem` paddings in `.section-wrap article:has(...)`; `--thread-bar-height: 3.5rem` duplicates "at most 56 px" in CONTEXT.md, prd, ui-inventory and the test. Name the 0.5rem or accept explicitly.
7. _template/doc.html `updateScrollSpy` - (perf, low) each frame during scroll reads all wrap rects, then always rewrites textContent, toggles classes on every ToC link and sets the select, even when the section did not change. Reads precede writes, rAF-throttled, passive listener: acceptable. Cheap win: early return when id unchanged (renderToc must still force a refresh). The `resize` listener is not rAF-throttled; reuse the same throttle.
8. ResizeObserver on #pinned-note (~line 2056): never disconnected, but the element lives as long as the page, and `syncPinnedNoteHeight` only sets a CSS variable, so no feedback loop. OK.
9. agents/ui-inventory.md - Thread bar bullet should cross-reference `--sticky-clearance` and the stacking with `#pinned-note` (one line). CONTEXT.md terms "Thread bar" and "Current section" and prd 4.2.15 are present and match code names; architecture.md and coop-api.md need no change.
10. Code comments: none added in JS/CSS/tests. OK.

Conventions: tests in tests/ui with `pytest.mark.ui`; speed budget uses named SPY_UPDATE_BUDGET_MS (200). test_template_version_tagging / test_doc_html_template_copy pass at version 57.

Re-review needed after items 1-5 are fixed.
