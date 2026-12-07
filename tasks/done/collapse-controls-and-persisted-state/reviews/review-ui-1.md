# UI review 1: collapse-controls-and-persisted-state (commit 38c2073)

Verdict: CHANGES REQUESTED

Method: real Chrome via Playwright, throwaway hub on port 8211 (stopped by PID), docs "many-sections" (10 sections: 4 with agent replies, finished, tag done, awaiting reply, default General/Artifacts, 60-line shared note + pending proposal) and "empty-note". Widths 1440, 1280, 1024, 768, 375. Screenshots: `tasks/review/collapse-controls-and-persisted-state/ui1/` (uncommitted).

## Changes requested

1. Corrupted `interactive-doc-reply-fold:<slug>` localStorage makes sections disappear. If the value is valid JSON but not an array (`42`, `true`, `{"a":1}`), `foldedReplyIds()` does `new Set(value)` and throws "is not iterable". Console: `section render failed for plan TypeError: number 42 is not iterable`. Result: the 4 sections that have replies (plan, design, risks, metrics) are not rendered at all (details count 6 instead of 10), no Fold buttons, and the user sees no error. Garbage (`{not json`), `null`, `[1,2,3]` and `"hello"` are fine, and the other two keys (`interactive-doc-collapse:*`, `coop.collapse.autoOpenOnReply`) survive every non-object/garbage value tested. Fix: in `foldedReplyIds()` accept only `Array.isArray` and fall back to `[]`. Evidence: `ui1/1280-09-fold-key-ok.png` vs `ui1/1280-09-fold-key-corrupt.png` (id lists 10 vs 6).

2. ToC click and scroll-spy disagree once everything is collapsed. After Collapse all, the page is shorter than the viewport, so late sections cannot reach the top. Clicking "Finished work" in the contents leaves the section visible (top 210px, below the 96px sticky bars) but the ToC highlight and the thread-bar breadcrumb say "Open question" (the at-page-bottom rule in the spy picks the last section). Clicking Design, Rollout, Plan and Open question is correct. The user clicked one thing and the header names another, which breaks the "which part am I looking at" principle. Suggested fix: after a ToC click, pin the highlight to the clicked section until the next user scroll, or make the at-bottom rule not override a section that is fully visible. Medium, partly pre-existing (spy from the earlier task) but made reachable by this feature. Evidence: `ui1/1280-08-toc-collapsed.png`.

## Minor (not blocking, record only)

3. Reply Fold/Unfold button is 20.8x20 px, 10 px text, no aria-label (visible text "Fold"/"Unfold" is its name, so it is accessible; only small). Control buttons are 22 px high (below 24 px, but spacing 8 px satisfies WCAG 2.5.8); the checkbox is 13 px but its label (153x16) is clickable.
4. A user who collapses General while a draft exists in it sees General open again after reload (draft wins). This matches "a draft opens its own section" and protects content, but is not documented in the UI.
5. A reply on a collapsed section clears its ToC unread dot on the next poll (the server marks it read); only the section dot remains. Hide outdated checks the ToC unread flag, so a finished section whose new reply was already marked read can be hidden while still carrying the section dot (the dot persists, so the reply is not lost).
6. Pre-existing, outside the task: agent-authored section `html`, `title` and `id` are interpolated raw (an id with a quote injected an `onclick` that fired; an `<img onerror>` in section html fired on load). User comments and replies are inert (sanitized). Agents are trusted writers of `state.json`, so recorded only.

## Verified OK (evidence)

- Controls: `#collapse-controls` sits inside `#new-section-panel`, grouped (`role=group`, aria-label), labelled "Collapse all", "Expand all", "Hide outdated", "Auto-open on new reply" (checkbox has a real label). At 1440/1280/1024/768 they share the row with "Add a new section" (panel height 36 px, no extra height). At 375 they wrap to a second row (panel 80 px, about 44 px extra). No cramping, nothing clipped at any width. With a normal doc (empty note) the first real section is not pushed; in my doc it starts at y 1240 only because of the 60-line shared note and proposal, which exist without this change. Screenshots `ui1/*-01-initial.png`, `ui1/*-collapsed.png`.
- Manual collapse of a normal section (Metrics, Plan) survives 4 reloads, including one after 1.5 s polling; General/Artifacts stay closed on plain reloads. Stored shape `{collapsed, seen}`, no hash of DOM.
- Collapse all, then reload: 0 open; Expand all, then reload: 10 open. Both one click.
- General draft: typed in General, reload: General open with draft restored, Artifacts stays closed.
- New agent reply on collapsed Metrics: dot appears (8 px, `rgb(225,29,72)` on white, contrast about 4.7:1, above the 3:1 needed for graphics, `role=img` with aria-label), section stays collapsed, still collapsed with dot after reload; opening clears the dot and it stays cleared after reload. Checkbox on: next reply opens the section; checkbox state persists across reload.
- Hide outdated: collapses finished-work and tagged-done only (plus nothing else); General/Artifacts/shared note excluded; sections with unread replies excluded; details count stays 10, ToC stays 11 entries, nothing removed; persists across reload. Rule is defined in code constants and documented.
- Fold/Unfold: works with Enter and Space, `aria-expanded` flips, folded state persists after reload and after a 6 s poll. `ui1/1280-06-folded-reply.png`.
- Keyboard: Enter on Collapse all, Space on Expand all, Enter on Hide outdated, Space on checkbox all work; Tab order is Collapse all, Expand all, Hide outdated, checkbox, then the board controls; default focus ring visible (1 px auto). 119 Tab stops walked with `elementFromPoint`: 0 focused elements covered by the sticky bars (WCAG 2.4.11).
- Corrupted collapse/auto-open storage (`[1,2,3]`, `"hello"`, `null`, `42`, `{not json`, object with bad entries): all 10 sections render, defaults hold, no page errors (except item 1 for the fold key).
- Hostile user content (comment and reply with script, img onerror, javascript: link): no PWNED flag, no matching markup in DOM.
- ToC click and scroll-spy with collapsed sections correct for Design, Rollout, Plan, Open question; scroll sequence 0..2700 px gives breadcrumb General, Notatka wspolna, Plan, Design, Metrics, Rollout (correct); never under the sticky bars (top >= 96).
- No horizontal overflow: scrollWidth equals viewport at all widths, including 375. No page errors; only the known favicon 404.

## Tests
`-m ui`, each file run alone: 0017_offline_outbox 2 passed; 0017_persist_drafts 15; 0017_sent_comment_rendering 3 deselected (no ui marker); 0036_0041 8; 0049 3; 0050 9; 0051 8; auto_growing 6; collapse_controls 10; contents_panel 6; sticky_thread_header 42. No failures. The suite has no test for non-array `reply-fold` storage or for ToC click with all sections collapsed (items 1, 2).
