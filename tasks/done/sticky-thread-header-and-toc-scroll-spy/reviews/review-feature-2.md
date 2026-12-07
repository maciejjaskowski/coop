# Feature review 2 - sticky-thread-header-and-toc-scroll-spy (ad0a931)

Verdict: APPROVED
Method: read round-1 reports and `git diff b8fbf16..ad0a931` (doc.html, docs, tests). Static review; UI tests not run (playwright is not installed in this venv).

## Round-1 items
- F1 hidden drafts: FIXED. `restoreDrafts()` (doc.html ~3625) opens the `<details>` it restores into; the `toggle` listener in `applyCollapse` stores the open state, so a re-render keeps it open. Test `test_restored_draft_opens_its_collapsed_default_section`. The optional hint is also done: `.default-section-hint` "Click to add a comment", shown only while collapsed (CSS `details[open] .default-section-hint`), test `test_untouched_default_section_hints_how_to_comment`.
- F2 way back to a collapsed General: FIXED by the hint plus PRD 4.2.15 and ui-inventory text ("clicking the heading opens it").
- F3a inline markdown: FIXED. `cleanMarkdownLine()` strips links, block prefixes and inline markers (snake_case kept). Test with `**Goal:** ... [the plan](url) with `care`**` gives "Goal: ship the plan with care".
- F3b heading first line: FIXED. `purposeLineOf()` prefers the first non-heading line; falls back to the heading.
- F3c duplicate with pinned preview: FIXED. Pinned preview and purpose share `cleanMarkdownLine()`; the purpose line hides while the collapsed pinned note shows the same text (`renderPurposeLine`, called from every `renderPinnedNote` path). Test covers collapsed and expanded.

## Regression checks
- Removal of per-section scroll-margin: replaced by `html { scroll-padding-top: var(--sticky-clearance) }`. All jump paths use `scrollIntoView` (`scrollToSection` ~2959, `reviewSharedNoteProposal` ~2089), which honour scroll-padding on the root scroller, so ToC click, `#toc-select`, pinned-note Review and the shared-note section still land below both bars. `renderPinnedNote` calls `syncPinnedNoteHeight()` synchronously, so Review (which collapses the bar first) uses the new height. No hash-jump code exists besides these. Tab focus now also clears the bars (new sweep tests at 1280 and 375, with and without a note).
- Page bottom: the lowest section becomes current even when short (new test).
- XSS: the purpose line uses `textContent`; the pinned preview uses `escapeHtml`; the `<img onerror>` test is kept (now behind a heading line).
- Acceptance criteria 1-7 unchanged; bar height, compact box and breadcrumb untouched.

## Notes (no change requested)
- Tests were not executed by me; the task file says the screenshots were regenerated.
- Edge: a lone `*` in prose ("2 * 3") is removed from the purpose line; cosmetic.
