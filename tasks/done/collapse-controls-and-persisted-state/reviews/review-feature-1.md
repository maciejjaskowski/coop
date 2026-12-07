# Feature review 1: collapse-controls-and-persisted-state (commit 38c2073)

Verdict: CHANGES REQUESTED

Unverified: UI tests need Playwright (not in venv); behaviour judged from code only. Backend suite (non-UI): 266 passed, 1 failed (tests/test_token_usage.py, sandbox-only, known).

## Acceptance criteria
1. Collapse all / Expand all, one click: MET (`_template/doc.html` initCollapseControls, `#collapse-all`, `#expand-all`).
2. Hide outdated: MET as a mechanism; the rule is an open product decision (below).
3. State survives reload: MET by code. The root-cause fix is sound: stored `collapsed` always wins in applyCollapse; the hash is no longer taken from DOM.
4. Keyed by section id, stable content only: MET. `contentKeyOf` hashes html, reply ids, items, tabs. User comments and DOM noise are excluded.
5. New reply gives dot, no re-open, unless auto-open: MET (applyCollapse `updated` branch and auto-open branch).
6. Replies foldable: MET (Fold/Unfold, `interactive-doc-reply-fold:<slug>`).

## Requested changes
1. `setSectionsCollapsed` (doc.html, after applyCollapse) writes `seen: el.dataset.contentKey` for every affected section. "Collapse all" therefore marks sections that carry an unseen update as seen: the dot is lost on the next reload. Collapse all must keep `seen` of sections that are updated (only Expand all and opening should advance `seen`). Add a UI test: updated dot, Collapse all, reload, dot still shown.
2. Corrupted storage can still crash render: `foldedReplyIds()` does `new Set(readStoredJson(REPLY_FOLD_KEY, []))`. Valid JSON that is not an array (`5`, `{}`) throws TypeError inside `bubble()` and breaks the whole render. Same class: `loadCollapseState()` returns a truthy non-object (`5`) and `state[id] = ...` is then ignored or throws. Guard with Array.isArray / plain-object checks; add a test that seeds bad values and asserts the page renders.
3. `test_hide_outdated_collapses_only_finished_or_done_sections` does not cover: tag `done`; a finished section WITH an unread reply staying open (`states[1]` is never asserted); General/Artifacts/shared note never collapsed. These are the rule's exclusions; add tests.
4. Behaviour change vs 124f16b, not stated in the task: before, "any change to a default section opens it"; now a stored-collapsed General/Artifacts stays collapsed and shows a dot on an agent reply. Consistent with criterion 5, but confirm with the product owner. Draft restore still opens its own section (restoreDrafts sets `open`, the toggle guard saves it) - OK by code. Existing tests `test_untouched_default_sections_stay_collapsed_across_reloads` and `test_empty_default_sections_start_collapsed_and_first_real_section_is_near_top` (tests/ui/test_sticky_thread_header_and_toc_scroll_spy.py) not run here: unverified.
5. `agents/ui-inventory.md` section 4.3 has a broken sentence: "A stored collapsed state always wins (see 12.1); restoring an unsent draft into it (`restoreDrafts()`). Its summary shows ..." Fix it and say that restoring a draft opens the section.
6. Auto-open key `coop.collapse.autoOpenOnReply` is global and uses another prefix than the per-doc keys (`interactive-doc-collapse:<slug>`, `interactive-doc-reply-fold:<slug>`). Global is acceptable for a user preference, but state it in prd/ui-inventory, or key it per doc.

## Product-owner question: what is "outdated"?
Implemented: top-level section with `implementation_status == finished` or tag `done` (case-insensitive), no unread reply, never General/Artifacts/shared note. "Hide outdated" only collapses.
Options:
- A (implemented): agent flag / tag. No state.json change, no ADR, works today. Weakness: depends on someone setting the flag; `done` is a free-text tag.
- B: explicit owner "Resolve" per section, stored in state.json. Most accurate; needs an ADR, API and UI.
- C: age-based (no activity for N days). Needs a named, configured constant; hides things by clock, surprising.
Recommendation: keep A now (cheap, reversible, uses the agent's own finished signal, `done` tag as manual override). Ask the owner to confirm that `finished` means "owner need not look again". Revisit B only if owners ask for an explicit resolve. The tooltip on the button already states the rule.

## Checks without findings
- Old entries without `seen` migrate: `entry.seen ?? contentKey` counts as seen.
- Sticky bars and pinned note: controls sit in `#new-section-panel` (not sticky); a keyboard-focus test checks the focused control is below the sticky bars (run unverified).
- Sanitizer: dot and fold button are template-generated, not inside `s.html`; the entry id goes through escapeHtml.
- Sensitive mode: only localStorage; no new network or content exposure.
- Task file moved todo -> review in the same commit; no unrelated changes.
